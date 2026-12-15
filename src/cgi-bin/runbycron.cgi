
########################################
#                                      #
#  Webcontrol periodic tasks core      #
#  Copyright 2022-26 Stanislav Didilev #
#                                      #
########################################

# скрипт запускающийся планировщиком заданий через определенныые промежутки времени и выполняющий периодические задания:
# - коррекцию даты и времени регулятора (если включена)
# - отправку сообщений об ошибках через telegram (если настроено и включено)
# - запуск обработки команд отправленных телеграм боту
# - проверка настроек и состояний, а также восстановление соединений wifi и vpn если это требуется
# - опрос состояния управляющих контактов (если включено)
# ничего в stdout не выводит, в случае ошибки просто завершает выполнение

# скрипт запускается через bash и все необходимые файлы с функциями подгружаются напрямую в основное тело скрипта
# также в тело основного скрипта подгружается скрипт с общими функциями для выбранной модели регулятора

if ($^P)
  {
	exit;
  }

# поскольку скрипт не запускается из под apache, а запускается через cron то относительные пути не работают

# задаем путь к папке cgi-bin (без знака "/" на конце)
$abs_location = "/var/www/cgi-bin";

# подключение файла конфигурации
require "/var/www/cgi-bin/config.cgi";

# пытаемся подключится к SQL
use DBI(); 

# подключаем необходимые модули
use MIME::Base64;
use Encode;
use JSON::MaybeXS;
use WWW::Telegram::BotAPI;
use IO::Socket::INET;

# глобальный флаг подключения к SQLite
$sql_connected = 1;

$dbh = DBI->connect("DBI:SQLite:dbname=$sql_db","","") or $sql_connected = 0;

# если нет подключения
if ($sql_connected)
  {
    $dbh->{sqlite_unicode} = 1;
  }
else # завершение скрипта
  {
    exit;
  }


# подключаемся к БД messagequeue (поскольку не является критичным для основного скрипта то не выходим при ошибке)
# глобальный флаг подключения к SQLite
$mq_sql_connected = 1;

$mq_dbh = DBI->connect("DBI:SQLite:dbname=$sql_mq_db","","") or $mq_sql_connected = 0;

# если подключение установлено то весь обмен в UTF 8
if ($mq_sql_connected)
  {
    $mq_dbh->{sqlite_unicode} = 1;
  }



### проверка статуса VPN соединения и его активация если оно отключено, но само подключение по VPN разрешено ###

# если VPN разрешен
if (&read_vpn_option("vpn_enabled") eq "yes")
  {
	# сначала проверяем есть ли ip адрес у VPN клиента
	my $retVal = `nmcli -t --fields IP4.ADDRESS con show webcontrol 2>&1`;

	# на всякий случай преобразуем возвращаемый текст в кодировку 1251
	$retVal = encode('Windows-1251', $retVal);

	# если нет ошибок, но адреса нет то запускаем соединение
	if ($? == 0 and $retVal !~/.+:([0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3})\//)
	  {
		eval {`sudo nmcli -t con up webcontrol 2>&1`};
	  }
  }


### проверка статуса WiFi соединения и его активация если оно отсоединено, но WiFi адаптер включен ###

# если WiFi адаптер работоспособен 
if (&check_wifi_adapter_is_working == 1)
  {
	# проверяем включен ли Wifi адаптер
	my $wifi_state = `sudo nmcli --colors no radio wifi 2>&1`;
	
	# если адаптер включен
	if ($wifi_state =~ /enabled/)
	  {
		# пытаемся получить ip адрес WiFi соединения (из профиля webcontrolwifi)
		my $retVal = `nmcli -t --fields IP4.ADDRESS con show webcontrolwifi 2>&1`;

		# на всякий случай преобразуем возвращаемый текст в кодировку 1251
		$retVal = encode('Windows-1251', $retVal);

		# убираем символы конца строки
		$retVal =~ s/\r+//g;
		$retVal =~ s/\n+//g;

		# если в БД есть сохраненный пароль wifi но IP адреса нет то запускаем соединение
		if (&read_vpn_option("wifipwd") ne "" and $retVal !~/.+:([0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3})\//)
		  {
			eval {`sudo nmcli -t con up webcontrolwifi 2>&1`};
		  }
	  } 
  }


### читаем значение опции включения взаимодействия через телеграм (исторически значится как уведомления) ###
# используется для действий ниже - поэтому читается здесь
$telegram_interaction_enabled = &read_notifications_option("notifications_enabled");

### читаем значение опции включения взаимодействия через NTFY ###
$ntfy_interaction_enabled = &read_notifications_option("ntfy_interaction_enabled");

# получаем имя для регулятора
$regulator_busname = &read_regulator_option("circuitname");

# получаем cgi имя файлов регулятора
$regulator_cgi_filename = &read_regulator_option("cgifilename");

# если не смогли получить circuitname регулятора и его cgifilename то выставляем флаг
if ($regulator_busname ne "" and $regulator_cgi_filename ne "")
  {
	# проверяем подключен ли адаптер и есть ли сигнал в шине
	($adapter_present, $ebus_connected) = &check_ebus_adapter_present_connected_to_ebus;
	
	# поверяем не находимся ли мы в ознакомительном режиме
	&check_eval_limitations;

	# если мы в ознакомительном режиме, но адаптер или шина не подключены - то выходим из ознакомительного режима
	if ($eval_limitation == 1 and ($adapter_present ne "yes" or $ebus_connected ne "yes"))
	  {
		$eval_limitation = 0;
	  }
	
	# запоминаем имя регулятора по шине
	$regulator_original_busname = $regulator_busname;

	# сразу формируем нужную опцию ebusctl для регулятора	
	$regulator_busname = "-c ".$regulator_busname;

	# получаем имя теплогенератора
	$heater_busname = &read_regulator_option("heatercircuitname");

	# если значение прочлось без ошибок (т.е. не пусто)
	if ($heater_busname ne "")
	  {
		# сразу формируем нужную опцию ebusctl	
		$heater_busname = "-c ".$heater_busname;
	  }

	# убираем ./ из начала относительного пути к папке скриптов регулятора
	$regulator_cgi_dir =~s /^\.\///g;


	### отправка уведомления о техобслуживании ###

	# читаем час когда нужно отправить уведомление
	my $send_hour = &read_regulator_option("maintenancehrnotification");

	# если час установлен 
	if ($send_hour =~/^[0-9]{1,2}$/)
	  {
		# получаем текущее время мини пк с Webcontrol (часы и минуты)
		my $webcontrol_minutes = (localtime(time))[1]*1;  
		my $webcontrol_hours = (localtime(time))[2]*1;

		# сравниваем час из настроек с текущим 	  
		if ($webcontrol_minutes >= 0 and $webcontrol_minutes < 2 and ($send_hour*1) == $webcontrol_hours)
		  {
			$maintenance_msg = "";
			
			# читаем флаг техобслуживания 
			my $maintenance_due = &return_empty_on_error(&ebusctl("read -f -n $regulator_busname MaintenanceDue"));

			# убираем знак возврата строки
			chomp($maintenance_due);
			
			# если уведомление активно то выводим соотвествующее сообщение
			if ($maintenance_due eq "1")
			  {
				# читаем дату техобслуживания 
				my $maintenence_date = &return_empty_on_error(&ebusctl("read -f $regulator_busname MaintenanceDate"));
				 
				
				if ($maintenence_date eq "")
				  {
					$maintenance_msg = "В регуляторе активно напоминание о техобслуживании.\n\n";
				  }
				else
				  {
					# убираем знак возврата строки
					chomp($maintenence_date);
					
					$maintenance_msg = "В регуляторе активно напоминание о техобслуживании <b>$maintenence_date</b>.\n\n"; 
				  }
				
				# добавляем подсказку об отключении уведомления
				$maintenance_msg = $maintenance_msg." Данное уведомление будет отправляться ежедневно, до тех пор пока в регуляторе будет активно уведомление о техобслуживании, либо в Webcontrol не будет отключена отправка данных уведомлений.";
			  }

			# если сообщение сформировано то добавляем его в очередь отправки
			if ($maintenance_msg ne "") 
			  {
				# формируем уведомление Telegram
				if ($telegram_interaction_enabled eq "yes")
				  {
					# добавляем сообщение в очередь 
					&place_messages_for_enabled_users_into_queue($maintenance_msg);
				  }
				  
				# если включено взаимодействие через NTFY сервер
				if ($ntfy_interaction_enabled eq "yes")
				  {
					# добавляем сообщение в очередь на отправку через NTFY сервер
					&place_messages_into_ntfy_queue(&markdown_convert($maintenance_msg, &read_notifications_option("ntfy_format_text")));
				  }
			  } 
		  }
	  }

	### автокоррекция отопительной кривой ###

	# читаем период проверки уличной температуры
	my $heatcurveautochangeperiod = &read_regulator_option("heatcurveautochangeperiod");
	
	# если пусто то выкл, если не пусто - то обрабатываем
	if ($heatcurveautochangeperiod =~/^(1|2|3|4|6)$/ and $adapter_present eq "yes" and $ebus_connected eq "yes")
	  {
		# создаем хэш условий часов в зависимости от периода
		my %period_time_conditions =();

		$period_time_conditions{"1"} = qr/^[0-9]{1,2}$/;
		$period_time_conditions{"2"} = qr/^(0|2|4|6|8|10|12|14|16|18|20|22)$/;
		$period_time_conditions{"3"} = qr/^(0|3|6|9|12|15|18|21)$/;
		$period_time_conditions{"4"} = qr/^(0|4|8|12|16|20)$/;
		$period_time_conditions{"6"} = qr/^(0|6|12|18)$/;

		# получаем шаблон
		my $pattern = $period_time_conditions{$heatcurveautochangeperiod};
		
		# получаем текущее время мини пк с Webcontrol (часы и минуты)
		my $webcontrol_minutes = (localtime(time))[1]*1;  
		my $webcontrol_hours = (localtime(time))[2]*1;

		# собщение об удачно проведенном изменении кривой / кривых
		my $operation_result_text = "";
		
		# инициализируем уличную температуру
		my $outside_temp = "";
		
		# если текущий час совпадает с заданным периодом то запускаем коррекцию 
		# debug if ($webcontrol_minutes > 0 and $webcontrol_hours =~/$pattern/)
		if ($webcontrol_minutes >= 10 and $webcontrol_minutes < 12 and $webcontrol_hours =~/$pattern/)
		  {
			# читаем температуру на улице из регулятора (т.к. может быть настроен сдвиг)
			$outside_temp = &return_empty_on_error(&ebusctl("read -f $regulator_busname DisplayedOutsideTemp"));

			# убираем возврат строки
			$outside_temp =~s /\x{0a}//g;
			
			# если температура считана успешно
			if ($outside_temp ne "")
			  {
				# округляем до сотых и превращаем температуру в целое число путем умножения на 10
				$outside_temp = &format_temperature($outside_temp)*10;
			
				# читаем настройки смены кривой для всех контуров
				
				
				# выводим строки с условиями 
				foreach my $hc_cnt (1..9)
				  {
					my ($this_heatcurve1, $this_t1, $this_heatcurve2, $this_t2, $this_heatcurve3) = &read_heat_curve_conditions_by_circuit_number($hc_cnt);
					
					# инициализируем переменную содержащую новое значение отопительной кривой 
					my $new_heatcurve = "";
					
					# проводим сравнение уличной температуры с заданными значениями и выставляем новое значение отопительной кривой
					if ($this_t1 ne "" and $outside_temp > ($this_t1*10))
					  {
						$new_heatcurve = $this_heatcurve2;
					  }
					
					if ($this_t2 ne "" and $outside_temp > ($this_t2*10))
					  {
						$new_heatcurve = $this_heatcurve3;
					  }
					
					if ($this_t2 ne "" and $outside_temp <= ($this_t2*10))
					  {
						$new_heatcurve = $this_heatcurve2;
					  }
				
					if ($this_t1 ne "" and $outside_temp <= ($this_t1*10))
					  {
						$new_heatcurve = $this_heatcurve1;
					  }

					# если новое значение кривой не пусто то пытаемся сравнить его с текщим значением для контура прочтенным из регулятора
					
					# пропускаем контур если для него не выставлено новое значение кривой 
					next if ($new_heatcurve eq "");
					
					# читаем текущее значение кривой
					my $current_heatcurve = &return_empty_on_error(&ebusctl("read -f $regulator_busname Hc".$hc_cnt."HeatCurve"));
					
					# убираем возврат строки
					$current_heatcurve =~s /\x{0a}//g;

					# если считанное значение кривой не пусто то сравниваем с новым значением
					if ($current_heatcurve ne "" and $new_heatcurve ne "" and ($current_heatcurve*100) != ($new_heatcurve*1))
					  {
						# записываем новую кривую в регулятор
						&ebusctl("write $regulator_busname Hc".$hc_cnt."HeatCurve ".($new_heatcurve/100));
						
						# задержка
						sleep (1);
						
						# читаем новое значение кривой
						my $saved_heatcurve = &return_empty_on_error(&ebusctl("read -f $regulator_busname Hc".$hc_cnt."HeatCurve"));
						
						# убираем возврат строки
						$saved_heatcurve =~s /\x{0a}//g;

						if (($saved_heatcurve*100) == ($new_heatcurve*1))
						  {
							# если значения совпадают то добавляем сообщение об изменении кривой
							$operation_result_text = $operation_result_text."Контур $hc_cnt: изменена кривая с $current_heatcurve на $saved_heatcurve\n";
						  }
					  } 
				  }
			  }
		  }


		# если кривые были изменены и подключена БД очередей отправки уведомлений то формируем и отправляем уведомление
		if ($mq_sql_connected == 1 and $operation_result_text ne "")
	      {
			# формируем заголовок
			$operation_result_text = "<b>Смена отопительной кривой по уличной температуре: ".($outside_temp/10)."°C</b>\n".$operation_result_text;
		
			# формируем уведомление Telegram
			if ($telegram_interaction_enabled eq "yes")
			  {
				# добавляем сообщение в очередь 
				&place_messages_for_enabled_users_into_queue($operation_result_text);
			  }
			  
			# если включено взаимодействие через NTFY сервер
			if ($ntfy_interaction_enabled eq "yes")
			  {
				# добавляем сообщение в очередь на отправку через NTFY сервер
				&place_messages_into_ntfy_queue(&markdown_convert($operation_result_text, &read_notifications_option("ntfy_format_text")));
			  }
		  }



	  }


	### автокоррекция даты и времени ###
	
	# читаем значение опции автокоррекции даты / времени
	$date_time_correction_enabled = &read_regulator_option("datetime_auto_correction_enabled");
	
	# если автокоррекция включена
	if ($date_time_correction_enabled eq "yes" and $adapter_present eq "yes" and $ebus_connected eq "yes")
	  {
		# пытаемся выполнить функцию автокоррекции (находится в соответствующем файле регулятора _common_subs.cgi) 	
		eval {&autocorrect_date_time;};
		
		# если ошибка
		if ($@)
		  {
			warn $@;
		  }
	  }


	### отправка значений на narodmon ###

	# получаем MAC адрес ethernet адаптера
	$ethernet_mac = &get_network_adapter_mac_address("ethernet");

	# если MAC адрес получен
	if ($ethernet_mac ne "")
	  {
		# проверяем разрашена ли отправка параметров на narodmon
		if (&read_notifications_option("narodmon_enabled") eq "yes" and $adapter_present eq "yes" and $ebus_connected eq "yes")
		  {
			# убираем двоеточия из MAC адреса
			$ethernet_mac =~ s/://g;
			
			# формируем строку пакета с идентификатором устройства
			$device_id_string = "#WBCTRL".$ethernet_mac."#Webcontrol\n";

			# получаем данные параметров в виде уже готовых строк для пакета
			$narodmon_data = &generate_narodmon_params_tcp_data;

			# если данные не пустые - то отправяем пакет на narodmon
			if ($narodmon_data ne "")
			  {
				&send_data_to_narodmon_tcp($device_id_string.$narodmon_data."##");
			  }
		  }
	  }

	
	### чтение состояния управляющих контактов ###

	# читаем номер порта usb gpio устройства для считывания состояния контакта 
	$usb_gpio_extender_port_number = &read_notifications_option("usb_gpio_extender_port_number");

	# чтение состояния включено
	if ($usb_gpio_extender_port_number =~/^[0-9]{1,2}$/)
	  {
		# добавляем текущую дату и время
		my $ext_contact_header = "<b>Управление при помощи внешнего контакта</b>\n\nДата и время: ".sprintf("%02d", (localtime(time))[3]).".".sprintf("%02d", ((localtime(time))[4]+1)).".".((localtime(time))[5] + 1900)."  ".sprintf("%02d", (localtime(time))[2]).":".sprintf("%02d", (localtime(time))[1])."\n\n";
		
		# читаем состояние входов
		$current_input_states = &read_usb_gpio_inputs($usb_gpio_extender_port_number);

		# если состояние считано успешно
		if ($current_input_states ne "")
		  {
			# инициализируем хэши, хранящие последнее состояние и номер функции для включенных действий
			my %last_state = ();
			my %prcfnid = ();

			# считываем настройки для включенных действия по входам
			my $this_sql_error = 0;

			my $sth = $dbh->prepare("SELECT input_number, laststate, prcfnid FROM extcontact WHERE enabled=1 ORDER BY input_number") or $this_sql_error = 1;
			$sth->execute() or $this_sql_error=1;

			if ($this_sql_error == 0)
			  {
				while(my @row = $sth->fetchrow_array())
					{
						# получаем данные из БД
						my $this_input_number = $row[0];
						my $this_last_state  = $row[1];
						my $this_fnid  = $row[2];
						
						# заполняем соответствующие хэши
						if ($this_input_number =~/^[0-9]{1,2}$/ and $this_last_state =~/^(0|1)$/ and $this_fnid =~/^[0-9]{1,2}$/)
						  {
							$last_state{$this_input_number} = $this_last_state;
							$prcfnid{$this_input_number} = $this_fnid;
						  }
					}

				$sth->finish();
			  }


			# формируем текст сообщения
			my $action_result_text = "";
			
			# флаг показа заголовка
			my $show_header = 0;
			
			# флаг действия
			my $action_flag="";
			
			# далее в цикле по всем входам, для которых разрешены действия проверяем их предыдущее состояние и на основе этого выполняем действие
			foreach my $input_number (sort { $a <=> $b } keys %last_state)
					{
						# сравниваем последнее состояние с текущим
						my $current_input_state = &extract_gpio_input_state($current_input_states,$input_number);

						# у входов инверсная логика 0-контакт замкнут, 1=контакт разомкнут
						# latstate: 0 - последнее действие = выключение, 1 - последнее действие = включение
						
						# если контакт замкнут и последнее действие было выключение то нужно запутить действие (передаем параметр вкл)
						if ($current_input_state eq "0" and $last_state{$input_number} eq "0")
						  {
							$show_header = 1;
							$action_flag="on_contact_close";
							$action_result_text = $action_result_text."<b>Изменилось состояние входа ".$input_number."</b>\n(контакт замкнут)\n";	
						  }

						# если контакт разомкнут и последнее действие было включение то нужно запустить действие (передаем параметр выкл)
						if ($current_input_state eq "1" and $last_state{$input_number} eq "1")
						  {
							$show_header = 1;
							$action_flag="on_contact_open";
							$action_result_text = $action_result_text."<b>Изменилось состояние входа ".$input_number."</b>\n(контакт разомкнут)\n";	
						  }
						
						# пытаемся выполнить действие
						$func_name = "ext_contact_action_".$prcfnid{$input_number}."_prc_code";
						
						# диагностический текст возвращаемый функцией (пустой текст означает что никаких действий не было произведено)
						my $run_action_return_text = "";
						
						# пытаемся выполнить функцию для обработки данного действия
						eval {$run_action_return_text = &$func_name($input_number, $current_input_state, $action_flag);};

						# если ошибка при выполнении подключаемой функции для данного действия
						if ($@)
						  {
							my $func_name = $ext_contact_action_nametext{$prcfnid{$input_number}};
							
							if ($func_name ne "")
							  {
								$func_name = "($func_name) ";
							  }
							
							$run_action_return_text="При выполнении назначенного действия ".$func_name."произошла ошибка!";
						  }
						
						# если вывод функции не пустой - то включаем заголовок и добавляем его и вывод функции к текущему выводу
						if ($run_action_return_text ne "")
						  {
							$show_header = 1;
							$action_result_text = $action_result_text."<i>".$run_action_return_text."</i>\n\n";
						  }
					}

			# если требуется то выводим заголовок со временем и датой
			if ($show_header == 1)
			  {
				$action_result_text = $ext_contact_header.$action_result_text;
			  }

			# если результирующий текст от всех действий не пусто и мы подключены к БД очереди сообщений - добавляем его на отправку
			if ($action_result_text ne "" and $mq_sql_connected == 1)
			  {
				# если разрешена отправка уведомлений Telegram 
				if ($telegram_interaction_enabled eq "yes")
				  {
					# добавляем сообщение в очередь Telegram 
					&place_messages_for_enabled_users_into_queue($action_result_text);
				  }
				
				# если включено взаимодействие через NTFY сервер
				if ($ntfy_interaction_enabled eq "yes")
				  {
					# добавляем сообщение в очередь на отправку через NTFY сервер
					&place_messages_into_ntfy_queue(&markdown_convert($action_result_text, &read_notifications_option("ntfy_format_text")));
				  }
			  }
		  }
		elsif ($mq_sql_connected == 1) # если произошла ошибка чтения состояния контактов и при этом разрешена отправка уведомлений - то добавляем сообщение в очередь
		  {
			# формируем сообщение об ошибке
			my $err_message = $ext_contact_header."Ошибка чтения состояния управляющих контактов - выполнение назначенных действий невозможно! Проверьте подключение и работоспособность USB GPIO устройства.\n\nЕсли USB GPIO устройство неисправно или отсутствует, то для прекращения получения данного уведомления выключите (через Web-интерфейс) управление системой при помощи внешнего контакта.";
			
			# если включено уведомление через телеграм
			if ($telegram_interaction_enabled eq "yes")
			  {
				&place_messages_for_enabled_users_into_queue($err_message);
			  }
			
			# если включено взаимодействие через NTFY сервер
			if ($ntfy_interaction_enabled eq "yes")
			  {
				# добавляем сообщение в очередь на отправку через NTFY сервер
				&place_messages_into_ntfy_queue(&markdown_convert($err_message, &read_notifications_option("ntfy_format_text")));
			  }
		  }	
	  }

	
	### отправка уведомлений о выходе давления теплоносителя за границы заданного диапазона (только если включено взаимодействие через телеграм)###

	if (($telegram_interaction_enabled eq "yes" or $ntfy_interaction_enabled eq "yes") and &read_notifications_option("syspress_notif_enabled") eq "yes" and $adapter_present eq "yes" and $ebus_connected eq "yes")
	  {
		# сначала читаем границы диапазона
		my $syspress_low_value = int(&read_notifications_option("syspress_low")*1);
		my $syspress_high_value = int(&read_notifications_option("syspress_high")*1);
		
		# проверям правильность значений границ диапазона
		if ($syspress_low_value >= 6 and $syspress_low_value <= 30 and $syspress_high_value >= 6 and $syspress_high_value <= 30 and ($syspress_high_value - $syspress_low_value) >= (int($syspress_range*10)))
		  {
			# читаем текущее давление в системе
			my $system_pressure = &return_empty_on_error(&ebusctl("read -f $regulator_busname WaterPressure"));
			$system_pressure =~ s/\x{0a}//g;

			if ($system_pressure ne "")
			  {
				# умножаем десятичное значение на 10 для перевода в целое и последующего сравнения
				$system_pressure = int($system_pressure*10);
			  
				# флаг нахождения в диапазоне
				my $syspressure_in_range = 1;
				
				# сообщение для уведомления
				$syspress_notify_message = "";
				
				# проверяем выходит ли текущее давление за пределы диапазона и если да - то выставляем соответствующий флаг
				if ($system_pressure < $syspress_low_value or $system_pressure > $syspress_high_value)
				  {
					$syspressure_in_range = 0;
				  }

				# читаем последний статус (в диапазоне ли давление) из БД чтобы понять нужно ли отправлять уведомление
				# возможные значения: inr|ofr|другое (inr - в диапазоне, ofr - вне диапазона)
				my $last_syspress_state = &read_notifications_option("syspress_laststate");	

				# проверяем изменилось ли состояние по сравнению с последней проверки сохраненной в БД
				if ($syspressure_in_range == 1 and ($last_syspress_state eq "ofr" or ($last_syspress_state ne "inr" and $last_syspress_state ne "ofr")))
				  {
					# формируем сообщение
					$syspress_notify_message = "Давление теплоносителя находится в пределах заданного диапазона ".&narodmon_prc_function_1($syspress_low_value/10)." - ".&narodmon_prc_function_1($syspress_high_value/10)." бар";
					
					# записываем результат проверки в ДБ
					eval {$dbh->do("INSERT OR REPLACE INTO notifications (optname,optvalue) VALUES ('syspress_laststate','inr')");};
				  }
				elsif ($syspressure_in_range == 0 and ($last_syspress_state eq "inr" or ($last_syspress_state ne "inr" and $last_syspress_state ne "ofr")))
				  {
					# формируем сообщение
					$syspress_notify_message = "Давление теплоносителя ".&narodmon_prc_function_1($system_pressure/10)." бар вышло за пределы заданного диапазона ".&narodmon_prc_function_1($syspress_low_value/10)." - ".&narodmon_prc_function_1($syspress_high_value/10)." бар";
					
					# записываем результат проверки в ДБ
					eval {$dbh->do("INSERT OR REPLACE INTO notifications (optname,optvalue) VALUES ('syspress_laststate','ofr')");};
				  }
				
				# если уведомление не пустое и подключена база очереди отправки сообщений - значит его необходимо отправить 
				if ($syspress_notify_message ne "" and $mq_sql_connected == 1)
				  {
					# добавляем текущую дату и время
					$syspress_notify_message = "<b>Уведомление о давлении теплоносителя в системе</b>\n\nДата и время: ".sprintf("%02d", (localtime(time))[3]).".".sprintf("%02d", ((localtime(time))[4]+1)).".".((localtime(time))[5] + 1900)."  ".sprintf("%02d", (localtime(time))[2]).":".sprintf("%02d", (localtime(time))[1])."\n\n".$syspress_notify_message;
					
					# если включено уведомление через телеграм
					if ($telegram_interaction_enabled eq "yes")
					  {
						# уведомляем телеграм - пользователей у которых включено уведомлентие 
						&place_messages_for_enabled_users_into_queue($syspress_notify_message);
					  }					
					
					# если включено взаимодействие через NTFY сервер
					if ($ntfy_interaction_enabled eq "yes")
					  {
						# добавляем сообщение в очередь на отправку через NTFY сервер
						&place_messages_into_ntfy_queue(&markdown_convert($syspress_notify_message, &read_notifications_option('ntfy_format_text')));
					  }
				  }
			  }
		  }
	  }	
	
	
	### проверка включена ли отправка СМС то устанавливаем соответствующие элементы хэша)
	### если включена отправка СМС то хэш не будет пустым

	# инициализируем нормера для СМС как элементы массива
	%sms_numbers = ();

	# читаем ключ API smspilot.ru
	$sms_api_key = &read_notifications_option("sms_apikey");
	
	# проверяем наличие API ключа
	if ($sms_api_key =~/^[A-Z0-9]{64}$/)
	  {
		# счетчик по циклу
		my $sms_number_cnt = 1;
		
		# цикл по сохраненным номерам
		while ($sms_number_cnt <= 2)
		  {
			# читаем номер  если уведомления для него включены
			if (&read_notifications_option("sms_phone".$sms_number_cnt."_enabled") eq "yes")
			  {
				$sms_numbers{$sms_number_cnt} = &read_notifications_option("sms_phone".$sms_number_cnt);
			  }
			
			# увеличиваем счетчик
			$sms_number_cnt += 1;
		  }
	  }

	
	### отправка уведомлений для ВСЕХ ТРАНСПОРТОВ ###
	### должна СТОЯТЬ ПОСЛЕДНЕЙ Т.К, В НЕЙ ВЫПОЛНЯЕТСЯ ОТПРАВКА СООБЩЕНИЙ, КОТОРЫЕ МОГУТ БЫТЬ ДОБАВЛЕНЫ В ОЧЕРЕДЬ В ПРЕДЫДУЩИХ ДЕЙСТВИЯХ ВЫШЕ ПО КОДУ ### 

	if ($telegram_interaction_enabled eq "yes" or $ntfy_interaction_enabled eq "yes" or keys %sms_numbers > 0)
	  {
		# читаем последний статус системы 
		$last_system_state = &read_notifications_option("laststate");

		# если пусто то инициализируем параметр
		if ($last_system_state eq "")
		  {
			# добавляем в таблицу статус "OOOOOOOOO" (все хорошо)
			eval {$dbh->do("INSERT INTO notifications (optname,optvalue) SELECT 'laststate','OOOOOOOOO' WHERE NOT EXISTS(SELECT 1 FROM notifications WHERE optname = 'laststate')");};

			#перечитываем последний статус системы 
			$last_system_state = &read_notifications_option("laststate");
		  }


		# если предыдущий статус не считался (т.е. пустой) то далее ничего не выполняем
		if ($last_system_state ne "")
		  {
			# чтение текущего статуса системы

			# значение по умолчанию 
			$notification_status = "";
			$notification_message = "";
			$sms_message = "";

			# далее пытаемся выполнить код в виде функции из файла общих функций соответствующего регулятора (_common_subs.cgi) 
			eval {($notification_status, $notification_message, $sms_message) = &check_regulator_heater_error_universal;};
			
			# если ошибка
			if ($@)
			  {
				warn $@;
			  }

			# если значение по умолчанию изменилось и не совпадает с предыдущим то надо отправлять уведомление 
			if ($notification_status ne "" and $notification_status ne $last_system_state)
			  {
				# обновляем laststate
				eval {$dbh->do("UPDATE notifications SET optvalue = ? WHERE optname = 'laststate'", undef, $notification_status);};

				# если все нормально с полключением к БД очереди отправки по всем транспортам
				if ($mq_sql_connected)
				  {
					# если включено взаимодействие через телеграм
					if ($telegram_interaction_enabled eq "yes")
					  {
						# уведомляем телеграм - пользователей у которых включено уведомлентие 
						&place_messages_for_enabled_users_into_queue($notification_message);
					  }
					
					# если включено взаимодействие через NTFY сервер
					if ($ntfy_interaction_enabled eq "yes")
					  {
						# добавляем сообщение в очередь на отправку через NTFY сервер
						&place_messages_into_ntfy_queue(&markdown_convert($notification_message, &read_notifications_option("ntfy_format_text")));
					  }
					
					# добавляем СМС сообщение на номер(а) в очередь на отправку СМС
					foreach my $phone (values %sms_numbers)
					  {
						# если номер корректный то добавляем сообщение в очередь на отправку смс
						if ($phone =~/^[0-9]+$/)
						  {
							&place_messages_into_sms_queue($phone, $sms_message);
						  }
					  }
				  }
			  }
		  }
	  }
  
	### отправка по всем транспортам ###
	# если все нормально с полключением к БД очереди отправки по всем транспортам
	if ($mq_sql_connected)
	  {
		# если включено взаимодействие через телеграм
		if ($telegram_interaction_enabled eq "yes")
		  {
			# запускаем процедуру отправки	
			&send_telegram_notifications;
		  }

		# если включено взаимодействие через NTFY сервер
		if ($ntfy_interaction_enabled eq "yes")
		  { 
			# запускаем процедуру отправки	
			&send_ntfy_notifications;
		  }

		# отправка смс (если токен API имеет верный формат)
		if ($sms_api_key =~/^[A-Z0-9]{64}$/)  
		  { 
			# запускаем процедуру отправки СМС
			&send_sms;
		  }
	  }
  } 


### обработка команд через NTFY сервер (если включено взаимодействие через NTFY сервер и разрешено выполнение команд)###
if ($ntfy_interaction_enabled eq "yes" and &read_notifications_option("ntfy_execute_commands") eq "yes")
  {
	# если найдены команды управления или запроса статуса, то ждем следующей команды в течение 30 секунд
	# если команда не найдена то выходим, если найдена - то ждем еще 30 секунд. Всего до 10 таких итераций.

	# кол-во раз когда мы проверяем наличие команд от пользователей боту 
	# берется из конфигурации из переменной $number_of_cmd_iterations

	# также произодим обработку запросов состояния от клиентов telegram (если есть)
	while ($number_of_cmd_iterations > 0)
	  {
		# если команд не поступило - сразу прерывем цикл
		last if (&process_ntfy_command_requests == 0);
		
		# уменьшаем счетчик итераций
		$number_of_cmd_iterations = $number_of_cmd_iterations - 1;
		
		# задержка для отправки команд пользователем боту
		sleep($high_interactive_mode_iteration_delay_sec);
	  }
  }
elsif ($telegram_interaction_enabled eq "yes") ### обработка команд телеграм бота (только если включено взаимодействие через телеграм и ВЫКЛЮЧЕНО взаимодействие через NTFY, либо выполнение команд NTFY запрещено)###
  {
	# если найдены команды управления или запроса статуса, то ждем следующей команды в течение 30 секунд
	# если команда не найдена то выходим, если найдена - то ждем еще 30 секунд. Всего до 10 таких итераций.

	# кол-во раз когда мы проверяем наличие команд от пользователей боту 
	# берется из конфигурации из переменной $number_of_cmd_iterations

	# также произодим обработку запросов состояния от клиентов telegram (если есть)
	while ($number_of_cmd_iterations > 0)
	  {
		# если команд не поступило - сразу прерывем цикл
		last if (&process_telegram_status_requests == 0);
		
		# уменьшаем счетчик итераций
		$number_of_cmd_iterations = $number_of_cmd_iterations - 1;
		
		# задержка для отправки команд пользователем боту
		sleep($high_interactive_mode_iteration_delay_sec);
	  }
  }  
  

# отключаемся от основной БД
&sql_disconnect;

# отключаемся от БД очереди сообщений
if ($mq_sql_connected)
  {
    # если подключены то отключаемся от базы
    $mq_dbh->disconnect();
  }

# тут должен по логике завершаться скрипт, но поскольку мы объединяем несколько кусков кода в один, то exit был убран

# ================== тут кончается сказка и начинается чистая правда (sub begin) ====================

# функция добавляет сообщения в очередь на отправку для тех телеграм пользователей, которым разрешена отправка уведомлений
# получает на входе текст сообщения, ничего не возвращает

sub place_messages_for_enabled_users_into_queue {

my $message_text = @_[0];

if ($message_text eq "")
  {
	return;
  }

my $this_sql_error=0;

# просматриваем весь список пользователей telegram которым нужно отправить сообщения
my $sth = $dbh->prepare("SELECT tlgid FROM telegramusers WHERE notifyuser=1") or $this_sql_error=1;
$sth->execute() or $this_sql_error=1;

if ($this_sql_error == 0)
  {
	while(my @row = $sth->fetchrow_array())
	  {
		# получаем данные о пользователе из БД
		my $this_tlguserid =$row[0];
		
		# добавляем уведомление в очередь отправки
		&place_messages_into_message_queue($this_tlguserid, $message_text);
	  }

	$sth->finish();
  }
	
return;

}

#-----------------------------------------------------------------------------------

# функция проверяет поступление команд от пользователей, добавленых в телеграм-бот системы
# после чего выполняет команду / отправляет пользователям от которых поступила данная команда текущий статус системы и записывает
# в БД наибольший message_id сообщения, с командой для избежания повторного исполнения команды. 
# возвращает 0 если команд не поступало или ошибка, и 1 если поступила хотя бы одна команда

sub process_telegram_status_requests {

# функции для обслуживания команд специфичных для выбранного регулятора добавляются динамически в тело скрипта из файла _common_subs.cgi для выбранного регулятора

# подключаемся к серверу телеграм

# инициализируем переменные 
my $result = "";
my $bot_error = 0;

# флаг обработки команды ботом
my $bot_cmd_processed = 0;

my %laststatusreqmsgid = ();
my %statusreqmsgid = ();
my %usercancontrol = ();

my %lastissuedbotcmd_name = ();
my %lastissuedbotcmd_text = ();

# читаем значение токена
$bot_token_value = &read_notifications_option("bot_token");

local $api = WWW::Telegram::BotAPI->new (token => $bot_token_value); # замена my

# задаем таймаут на операцию в секундах
$api->agent->timeout($telegram_timeout_sec);

# пытаемся получить имя нашего бота (если ошибка то выходим)
$result = eval { $api->getMe->{result}{username} } or  $bot_error = 1;

# если ошибка подключения
if ($bot_error == 1 or $result eq "")
  {
	return 0;
  }
			
# далее получаем список id телеграм - пользователей и последние значения message_id сообщения с валидными командами для каждого пользователя
$this_sql_error = 0;

my $sth = $dbh->prepare("SELECT tlgid, statusreqmsgid, usercancontrol FROM telegramusers") or $this_sql_error=1;
$sth->execute() or $this_sql_error=1;

if ($this_sql_error == 1)
  {
	return 0;
  }
else
  {
	while(my @row = $sth->fetchrow_array())
	  {
		# проверяем есть ли id пользователя телеграм
		if ($row[0] ne "")
		  {
			# получаем последнее значение message_id сообщения от данного пользователя с командой "status" и заносим его в хэш
			$laststatusreqmsgid{$row[0]} = $row[1];
		  
			# добавляем значение параметра usercancontrol в отдельный хэш
			$usercancontrol{$row[0]} = $row[2];
		  }
	  }
	$sth->finish();
  }

# получаем количество ключей в хэше tlgid пользователей
my $tlg_users_cnt = keys %laststatusreqmsgid;
			
# если пользователей в массиве нет то выходим 
if ($tlg_users_cnt == 0 )
  {
	return 0;
  }


# далее читаем последние сообщения отправленные боту и ищем в них текст "статус"

# сколько сообщений "назад" просматриваем в поисках команды от пользователя (x100)
my $iterations = 3;

# цикл по группам сообщений (просматриваем по 100 штук)
while ($iterations > 0 )
	{
		# генерируем сдвиг (offset)
		my $offset = -100 * $iterations;
		
		# читаем последние сообщения
		$updates = eval { $api->getUpdates({timeout => 5, offset => $offset, limit => 100, allowed_updates => ['message']}); } or $bot_error = 1;

		# если ошибка
		if ($bot_error == 1)
		  {
			# сразу выходим из цикла
			last;
		  }	
		else
		  {
			# получаем количество событий в группе из 100 прочитанных событий
			my $events_cnt = @{$updates->{"result"}}; 
			
			# далее в пределах группы ищем нужный текст сообщения
			for my $u (@{$updates->{"result"}}) 
			  {     
				# получаем текст сообщения отправленного боту (UTF8)
				my $text = $u->{"message"}{"text"};
				
				# заменяем несколько пробелов одним
				$text =~ s/ +/ /g;
				
				# убираем последний пробел
				$text =~ s/ $//g;

				# убираем первый пробел
				$text =~ s/^ //g;
				
				# убираем символы конца строки
				$text =~ s/\r+//g;
				$text =~ s/\n+//g;

				# переводим все в нижний регистр
				$text = lc($text);

				# переводим текст в кодировку 1251
				$text = encode('Windows-1251', $text);
				
				# ищем текст команд в том тексте что отправлен боту
				my $found_bot_cmd = &find_bot_command($text); 
				
				# если найдена команда боту
				if ($found_bot_cmd ne "")
				  {
					my $chatid = $u->{"message"}{"chat"}{"id"};
					my $chatmsgid = $u->{"message"}{"message_id"};
					
					
					# проверяем есть ли у нас такой пользователь (существует ли такой ключ в хэше) и правильный ли формат message_id (только цифры)
					if (exists $laststatusreqmsgid{$chatid} and $chatmsgid =~/^[0-9]+$/)
					  {
						# заполняем соответсвующие хэши названием и содержимым последней команды
						$lastissuedbotcmd_name{$chatid} = $found_bot_cmd;
						$lastissuedbotcmd_text{$chatid} = $text;
						
						# проверяем есть ли найденные ранее message_id для данного пользователя 
						if (exists $statusreqmsgid{$chatid})
						  {
							# если новый message_id больше чем старый то заменяем старый на новый
							if (($chatmsgid*1) > ($statusreqmsgid{$chatid}*1))
							  {
								$statusreqmsgid{$chatid} = $chatmsgid;
							  }
						  }
						else # message_id для данного пользователя ранее не найден - устанавливаем
						  {
							$statusreqmsgid{$chatid} = $chatmsgid*1;
						  }						
					  }	  
	
				  }
			  }

			# как только количество событый становится меньше 100 значит это последняя группа и больше групп по 100 сообщений нет - выходим
			if ($events_cnt < 100)
			  {
				last;
			  }
		  }				
		
		# переходим к следующей итерации (группе из 100 сообщений)
		$iterations -= 1;
	}

# проверяем найдены ли сообщения с запросом статуса (т.е. размер хэша %statusreqmsgid)
my $found_statusreqmsg_cnt = keys %statusreqmsgid;
			
# если сообщения с запросом статуса не найдены то выходим 
if ($found_statusreqmsg_cnt == 0 )
  {
	return 0;
  }

# инициализируем текст сообщения со статусом системы
local $system_status_message = "Ошибка при получении статуса системы";

# инициализируем уведомление для других телеграм-пользователей (об успешном выполнении команды - если это требуется) 
local $notify_other_tlg_users_message = "";

# инициализируем id телеграм пользователя кто выполнил команду
local $tlguser_id_who_executed_cmd = "";

# инициализируем кол-во полученных команд
my $bot_cmd_received = 0;

# ищем пользователей которые отправили команды управления боту
# далее в цикле по найденным пользователям сравниваем найденный и последний id сообщения с командой, занесенный в БД
foreach my $tmp_tlguserid (keys %statusreqmsgid)
      {
        # если команда "статус" то пропускаем 
		next if ($lastissuedbotcmd_name{$tmp_tlguserid} eq "status");
		
		# если в базе значение отсутствует то устанавливаем новое или если более новое не равно старому - то заносим новое значение в БД
		if (($laststatusreqmsgid{$tmp_tlguserid} !~/^[0-9]+$/) or (($laststatusreqmsgid{$tmp_tlguserid}*1) != ($statusreqmsgid{$tmp_tlguserid}*1)))
		  {
			# заносим новое значение id сообщения с запросом статуса в БД
			$dbh->do("UPDATE telegramusers SET statusreqmsgid = ? WHERE tlgid = ?", undef, $statusreqmsgid{$tmp_tlguserid}, $tmp_tlguserid);

			# устанавливаем флаг выполнения команды
			$bot_cmd_processed = 1;
			
			# инициализируем сообщение о результатах выполнения команды
			local $run_bot_cmd_status_message = "";
			
			# проверяем права на управление
			if ($usercancontrol{$tmp_tlguserid} eq "1")
			  {
				# смотрим какая это по счету команда в текущем сеансе обработки
				# обрабатывается только первая команда - остальные отбрасываются
				if ($bot_cmd_received == 0)
				  {
					# статус выполнения команды по умолчанию
					$run_bot_cmd_status_message = "При выполнении команды произошла внутренняя ошибка";

					$func_name = "run_bot_cmd_".$lastissuedbotcmd_name{$tmp_tlguserid};
					
					# пытаемся выполнить функцию для обработки данной команды 
					eval {($run_bot_cmd_status_message, $notify_other_tlg_users_message) = &$func_name($lastissuedbotcmd_text{$tmp_tlguserid});};
									
					# увеличиваем счетчик
					$bot_cmd_received = 1;
					
					# запоминаем id телеграм пользователя, выполневшего команду  
					$tlguser_id_who_executed_cmd = $tmp_tlguserid;
				  }
				else # вторая команда в обработке
				  {
					# выводим сообщение что команда не выполнена
					$run_bot_cmd_status_message = "Команда не выполнена, т.к. выполнялась команда полученная от другого телеграм пользователя.";	
				  }
			  }
			 else # выводим сообщение что нет прав 
			  {
				if ($lastissuedbotcmd_name{$tmp_tlguserid} eq "help")
				  {
					$run_bot_cmd_status_message = "Справка доступна только для пользователей, которым разрешено управление системой через телеграм-бота.";
				  }					
				else 
				  {
					$run_bot_cmd_status_message = "У данного пользователя выключено управление системой через телеграм-бота.";	 
				  }
			  }

            # если сообщение больше 4096 символов (вывод справки), то разбиваем его на несколько сообщений
	
			# флаг продолжения
			my $can_continue = 1;
			
			while ($can_continue == 1)			
			     {
					if (length($run_bot_cmd_status_message) > 4096)
					  {
						$this_message_text = substr($run_bot_cmd_status_message, 0, 4096);
						$run_bot_cmd_status_message = substr($run_bot_cmd_status_message, 4096);
					  }
					else
					  {
						$this_message_text = $run_bot_cmd_status_message;
						$can_continue = 0;
					  }
			
					# перекодируем сообщение
					my $run_bot_cmd_status_message_utf = decode('Windows-1251', $this_message_text);
					  
					# отправлем результат пользователю
					eval { $api->sendMessage({chat_id => $tmp_tlguserid, text => $run_bot_cmd_status_message_utf, parse_mode => "HTML"})->{ok} };
		 
					# задержка в 1с чтобы не превысить ограничения Telegram
					sleep(1);
				 }
		  }

	  }

# если требуется известить остальных телеграм-пользователей об изменении в результате выполнения команды (опция включена и есть id пользователя и сообщение)
if ($notify_other_tlg_users_message ne "" and $tlguser_id_who_executed_cmd =~/^[0-9]+$/ and &read_notifications_option("notify_other_tlg_users") eq "yes")
  {
	# отправляем уведомления всем остальным телеграм пользователям (кроме того, кто выполнил команду)
	&notify_other_telegram_users($tlguser_id_who_executed_cmd, $notify_other_tlg_users_message);
  }


# только после того как мы попытались выполнить команды можно показывать статус, т.к. он мог измениться

# далее в цикле по найденным пользователям сравниваем найденный и последний id сообщения с запросом статуса, занесенный в БД
foreach my $tmp_tlguserid (keys %statusreqmsgid)
      {
        # если команда не "статус" то пропускаем данную запись хэша 
		next if ($lastissuedbotcmd_name{$tmp_tlguserid} ne "status");
		
		# если в базе значение отсутствует то устанавливаем новое или если более новое не равно старому - то отправляем уведомление и заносим новое значение в БД
		if (($laststatusreqmsgid{$tmp_tlguserid} !~/^[0-9]+$/) or (($laststatusreqmsgid{$tmp_tlguserid}*1) != ($statusreqmsgid{$tmp_tlguserid}*1)))
		  {
			# заносим новое значение id сообщения с запросом статуса в БД
			$dbh->do("UPDATE telegramusers SET statusreqmsgid = ? WHERE tlgid = ?", undef, $statusreqmsgid{$tmp_tlguserid}, $tmp_tlguserid);


			# устанавливаем флаг выполнения команды
			$bot_cmd_processed = 1;
			
			# если текст статуса системы не изменился, то значит статус системы не получен и его надо сформировать (делается в отдельном cgi файле для каждого регулятора, присваивается переменная $system_status_message)
			if ($system_status_message eq "Ошибка при получении статуса системы")
			  {
				# функция чтения статуса должна называться [generate_system_status_text_for_tlgbot] и находится в common_subs.cgi специфичном для данного регулятора 
				eval {$system_status_message = &generate_system_status_text_for_tlgbot;};
			  }

			# отправляем сообщение пользователю
			my $system_status_message_utf = decode('Windows-1251', $system_status_message);
			eval { $api->sendMessage({chat_id => $tmp_tlguserid, text => $system_status_message_utf, parse_mode => "HTML"})->{ok} };

			# задержка в 1с чтобы не превысить ограничения Telegram
			sleep(1);
		  }
	  }

return $bot_cmd_processed;

}

# --------------------------------------------------------------------------------

# функция ищет в тексте отправленном телеграм боту доступные команды
# при нахождении возвращает имя команды
# если ничего не найдено, возвращает ""

sub find_bot_command{

my $text_to_analyse = @_[0];

# просматриваем хэш доступных команд и ищем совпадение
foreach my $tmp_bot_cmd (keys %bot_commands)
      {
		# получаем шаблон
		my $pattern = $bot_commands{$tmp_bot_cmd};
	  
		if ($text_to_analyse =~/$pattern/)
		  {
			return $tmp_bot_cmd;
		  }
	  }	

return "";

}

#-----------------------------------------------------------------------------------

# функция отправляет сообщения из очереди отправки, и после успешной отправки удаляет сообщение из очереди
# ничего не возвращает
# если в процессе отправки произошли ошибки то сразу выходит

sub send_telegram_notifications {

# далее удаляем из очереди сообщения хранящиеся там более заданного кол-ва дней (если, например, у этих сообщений постоянные ошибки при отправке)
$mq_dbh->do("DELETE FROM msgqueue WHERE julianday('now') - julianday(msgdatetime) > ?", undef, $max_message_queue_life_days) or return;


# читаем количество сообщений в очереди
my $this_sql_error = 0;
my $msg_cnt = "";

my $sth = $mq_dbh->prepare("SELECT COUNT(msgid) FROM msgqueue") or $this_sql_error=1;
$sth->execute() or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
    $msg_cnt = $row[0];
    $sth->finish();
  }
else
  {
	return;
  }

# если нет сообщений
if ($msg_cnt eq "" or $msg_cnt eq "0")
  {
	return;
  }

# подключаемся к серверу телеграм

# инициализируем переменные 
my $result = "";
my $bot_error = 0;

# читаем значение токена
$bot_token_value = &read_notifications_option("bot_token");

my $api = WWW::Telegram::BotAPI->new (token => $bot_token_value); 

# задаем таймаут на операцию в секундах
$api->agent->timeout($telegram_timeout_sec);

# пытаемся получить имя нашего бота (если ошибка то выходим)
$result = eval { $api->getMe->{result}{username} } or  $bot_error = 1;

# если ошибка подключения
if ($bot_error == 1 or $result eq "")
  {
	return;
  }
			
# далее в цикле по всем сообщениям производим их отправку
$this_sql_error = 0;

my $sth = $mq_dbh->prepare("SELECT msgid, tlgid, msgtext FROM msgqueue ORDER BY msgdatetime") or $this_sql_error=1;
$sth->execute() or $this_sql_error=1;

if ($this_sql_error == 1)
  {
	return;
  }
else
  {
	while(my @row = $sth->fetchrow_array())
	  {
		my $msg_id    = $row[0];
		my $usertlgid = $row[1];
		my $msgtext   = $row[2];
		
		# проверяем все ли нужные значения получены
		if ($msg_id ne "" and $usertlgid ne "" and $msgtext ne "") 
		  {
			# флаг удаления сообщения
			my $delete_message = 0;
			
			# проверяем есть ли такой Telegram пользователь и если есть то включена ли отправка ему уведомлении - если нет то удаляем сообщение
			my $is_messageable = &is_telegram_user_messageable($usertlgid);

			if ($is_messageable eq "1")
			  {
				# флаг ошибки отправки сообщения	
				my $bot_error = 0;
				
				# отправляем сообщение
				$sendmsg_result =  eval { $api->sendMessage({chat_id => $usertlgid, text => $msgtext, parse_mode => "HTML"})->{ok} } or $bot_error = 1;
							
				if ($bot_error == 0 and $sendmsg_result == 1)
				  {
					$delete_message = 1;
				  }
			  }
			elsif ($is_messageable eq "0")
			  {
				$delete_message = 1;
			  }
			
			# если отправка успешна или это требуется то удаляем сообщение
			if ($delete_message)
			  {
				eval {$mq_dbh->do("DELETE FROM msgqueue WHERE msgid = ?", undef, $msg_id);};
			  }
		  }
		
		# задержка в 1с чтобы не превысить ограничения Telegram
		sleep(1);
	  }
	$sth->finish();
  }

return;

}

#-----------------------------------------------------------------------------------

# функция проверяет наличие в БД пользователя с таким Telegram id и включена ли для него отправка сообщений
# получает Telegram id (chat id)
# если есть пользователь и отправка для него включена - возвращает 1,
# если нет пользователя или пользователь есть, но отправка для него выключена то 0, 
# если ошибка - возвращает пусто.

sub is_telegram_user_messageable{

my $tlgid = @_[0];

my $this_sql_error = 0;
my $cnt = "";

my $sth = $dbh->prepare("SELECT COUNT(tlgid) FROM telegramusers WHERE tlgid = ?1 AND notifyuser = 1") or $this_sql_error=1;
$sth->execute($tlgid) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
    $cnt = $row[0];
    $sth->finish();
  }

return $cnt;

}

# --------------------------------------------------------------------------------

# функция отправляет уведомления всем телеграм пользователям у которых они разрешены за исключением телеграм пользователя,
# чей id ей передается. В случае ошибки ничего не возвращает
# поскольку используется внутри другой функции использует уже подготовленный хэндлер telegram:bot:api

sub notify_other_telegram_users {

my $exclude_id = @_[0];
my $notify_msg = @_[1];

my $show_tlguser = "";

# инициализируем флаг ошибки
my $this_sql_error = 0;

# получаем имя пользователя по его tlgid 
my $sth = $dbh->prepare("SELECT tlgnickname FROM telegramusers WHERE tlgid = ?1") or $this_sql_error=1;
$sth->execute($exclude_id) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
	my @row = $sth->fetchrow_array();
	my $tlgusername = $row[0];
	$sth->finish();

	# перекодируем из кодировки (UTF-8) в кодировку 1251   
	$tlgusername = encode('Windows-1251', $tlgusername);
  
	# заменяем символы, которые могут повредить вывод (в режиме parse_mode = html телеграм - бот ничего не отвечает если есть недопустимая разметка)
	$tlgusername =~ s/</&lt;/g;
	$tlgusername =~ s/>/&gt;/g;
  
	if ($tlgusername ne "")
	  {
		$show_tlguser = "<b>\@".$tlgusername."</b> (".$exclude_id.")";
	  }			  
	else
	  {
		$show_tlguser = "<b>\@".$exclude_id."</b>";
	  }
  }
else # ошибка sql
  {
	return;
  }

# создаем сообщение уведомления
my $other_users_notification_message_utf = decode('Windows-1251', "Пользователем телеграм ".$show_tlguser." произведены следующие изменения:\n".$notify_msg);

# отправляем уведомления остальным пользователям
my $sth = $dbh->prepare("SELECT tlgid FROM telegramusers WHERE notifyuser=1 AND tlgid != ?1") or $this_sql_error=1;
$sth->execute($exclude_id) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
	# цикл по пользователям
	while(my @row = $sth->fetchrow_array())
	    {
			# получаем данные из БД и перекодируем из кодировки (UTF-8) в кодировку 1251
			my $this_tlgid = encode('Windows-1251', $row[0]);
			  
			# отправлем результат пользователю
			eval { $api->sendMessage({chat_id => $this_tlgid, text => $other_users_notification_message_utf, parse_mode => "HTML"})->{ok} };
 
			# задержка в 1с чтобы не превысить ограничения Telegram
			sleep(1);
		}
  }

return;

}

#-----------------------------------------------------------------------------------

# функция добавляет сообщения в очередь на отправку
# получает telegramid и само сообщение
# ничего не возвращает - даже при ошибке

sub place_messages_into_message_queue {

# читаем входные параметры
my ($this_tlguserid, $notification_message) = @_;

# если любой из параметров пустой то выходим
if ($this_tlguserid eq "" or $notification_message eq "")
  {
	return;
  }
  
# перекодируем из кодировки 1251 в кодировку (UTF-8)  
$notification_message = decode('Windows-1251', $notification_message);

# записываем сообщение в таблицу 
$mq_dbh->do("INSERT INTO msgqueue (tlgid, msgtext) VALUES (?, ?)", undef, $this_tlguserid, $notification_message) or return;

return;

}

# --------------------------------------------------------------------------------

# функция отправляет данные через TCP соединение на narodmon.ru
# на входе получает соедржимое пакета для отправки 
# в случае возникновения ошибки ничего не возращает 

sub send_data_to_narodmon_tcp{

my $data_packet = @_[0];

if ($data_packet eq "")
  {
    return;
  }

my $socket = IO::Socket::INET->new(
PeerAddr=> $narodmon_servername,
PeerPort => $narodmon_serverport,
Proto => 'tcp',
Timeout => $narodmon_connection_timeout,
Type => SOCK_STREAM) or return;

# отправляем запрос
if (!$socket->send($data_packet, 0))
  {
    $socket->close();
    return;
  }

# Закрываем сокет
$socket->close();

return;

}

# --------------------------------------------------------------------------------

# функция формирует тело TCP запроса для отправки данных на narodmon
# в случае ошибки возвращает пусто

sub generate_narodmon_params_tcp_data{

my $strings = "";
my $this_sql_error = 0;

# выводим весь список
my $limit = "";

# если мы в ознакомительном режиме то выводим только один параметр
if ($eval_limitation == 1)
  {
	$limit = " LIMIT 1";
  }

my $sth = $dbh->prepare("SELECT circuitname_paramname, sensorname, sensorcomment, valueposition, prcmethod FROM narodmon ORDER BY sensorname".$limit) or $this_sql_error = 1;
$sth->execute() or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    while(my @row = $sth->fetchrow_array())
	    {
			# получаем данные из БД
			my ($this_circuitname, $this_paramname) = split(/;/, $row[0]);
			my $this_sensorname = $row[1];
			my $this_sensorcomment = $row[2];
			my $this_valueposition = $row[3];
			my $this_prcmethod = $row[4];
			
			# читаем значение парметра
			my $param_value = &return_empty_on_error(&ebusctl("read -f -n -c $this_circuitname ".$this_paramname));

			# убираем возврат строки
			$param_value =~ s/\x{0a}//g; 

			# если значение пустое - пропускаем этот параметр
			next if ($param_value eq "");
			  
			# далее перекодируем комментарии к имени датчика из кодировки (UTF-8) в кодировку 1251   
			$this_sensorcomment = encode('Windows-1251', $this_sensorcomment);
			
			# проверяем есть ли данные
			if ($this_sensorname ne "" and $this_sensorcomment ne "" and $this_valueposition =~/^[0-9]{1,2}$/ and $this_prcmethod =~/^[0-9]{1,2}$/)
			  {
				# выбираем под-значение пераметра (в соотвествии с текущими настройками) для отправки на narodmon 
				$param_value = &prepare_narodmon_param_value($param_value,$this_valueposition);
								
				# если идет обработка зачения		
				if (($this_prcmethod*1) > 0)
				  {
					# формируем название выполняемой функции
					my $func_name = "narodmon_prc_function_".$this_prcmethod;
				
					# пытаемся выполнить функцию для обработки значения
					eval {$param_value = &$func_name($param_value);};
				  }	
			
				if ($param_value ne "")
				  {
					# добавляем строку в таблицу       
					$strings=$strings."#$this_sensorname#$param_value#$this_sensorcomment\n";
				  }
			  }
		}

 	$sth->finish();

  }

return $strings;

}


#-----------------------------------------------------------------------------------

# функция добавляет сообщения в очередь на отправку SMS
# получает номер телефона и само сообщение
# ничего не возвращает - даже при ошибке

sub place_messages_into_sms_queue {

# читаем входные параметры
my ($this_phone, $sms_message) = @_;

# если любой из параметров пустой то выходим
if ($this_phone eq "" or $sms_message eq "")
  {
	return;
  }

# перекодируем из кодировки 1251 в кодировку (UTF-8)  
$sms_message = decode('Windows-1251', $sms_message);

# записываем сообщение в таблицу 
$mq_dbh->do("INSERT INTO smsqueue (phone,smstext) VALUES(?,?)", undef, $this_phone,$sms_message) or return;

return;

}

# --------------------------------------------------------------------------------

# функция добавляет сообщения в очередь на отправку через NTFY сервер
# получает сообщение для отправки
# ничего не возвращает - даже при ошибке

sub place_messages_into_ntfy_queue {

# читаем входные параметры
my $this_message = @_[0];

# если любой из параметров пустой то выходим
if ($this_message eq "")
  {
	return;
  }

# перекодируем из кодировки 1251 в кодировку (UTF-8)  
$this_message = decode('Windows-1251', $this_message);

# записываем сообщение в таблицу 
$mq_dbh->do("INSERT INTO ntfyqueue (message) VALUES(?)", undef, $this_message) or return;

return;

}

# --------------------------------------------------------------------------------

# функция преобразует условную разметку текста. на входе получает текст в псевдо-html разметке телеграм. 
# На выходе возвращает текст в разметке NTFY (если вторым параметром передается "yes"), в проитвном случае убирает всю разметку

sub markdown_convert {

# читаем входные параметры
my $this_text = @_[0];
my $use_markdown = @_[1];

if ($use_markdown eq "yes")
 {
	# bold
	$this_text =~ s/<\/?b>/**/g;
	$this_text =~ s/<\/?strong>/**/g;	
	
	# italic
	$this_text =~ s/<\/?i>/*/g;
  } 
else
  {
	# no bold
	$this_text =~ s/<\/?b>//g;
	$this_text =~ s/<\/?strong>//g;	
	
	# no italic
	$this_text =~ s/<\/?i>//g;
  }

return $this_text;

}

# --------------------------------------------------------------------------------

# функция выполняет проверку ошибок регулятора и теплогенератора или нескольких теплогенераторов - последнее в случае наличия каскадного подключения
# код выполняется из файла runbycron.cgi (там проверяется включена ли опция уведомлений)

# возвращет три переменные: статус уведомления(см ниже), также текстовое описание c расшифровкой статуса и текст смс с мнемоническим представлением состояния устройств

# статус уведомления - это текстовая переменная фикс. длины в 9 символов, где каждый символ содержит состояние каждого опрашиваемого устройства
# макс возможное кол-во опрашиваемых устройств 9 (регулятор + основной теплогенератор + до 7 теплогнераторов в касакаде) 
# возможные значения: 
# O - устройство работает нормально
# E - устройство сообщает об ошибке и есть код ошибки 
# X - не удалось прочитать состояние устройства

# поскольку переменная фиксированной длины (на макс кол-во устройств), то в случае отсутсвия устройств их состояние всегда "O"
# таким образом при изменеиии любого из 9 символов определяется что состояние системы изменилось и отправляется уведомление 

sub check_regulator_heater_error_universal {

# формируем текущую дату и время

my $year  = ((localtime(time))[5] + 1900);
my $month = sprintf("%02d", ((localtime(time))[4]+1));
my $day   = sprintf("%02d", (localtime(time))[3]);

my $hr  = sprintf("%02d", (localtime(time))[2]);
my $min = sprintf("%02d", (localtime(time))[1]);

# собираем дату и время для текстового уведомления
my $date_stamp = $day.".".$month.".".$year."  ".$hr.":".$min."\n";

# создаем массив для создания текста смс сообщения
my @sms_template = ($year,$month,$day,$hr,$min,"","","","","","","","","","");

# формируем смс статус подключения по ebus (используем глобальные переменные $adapter_present, $ebus_connected) 
if ($adapter_present eq "yes" and $ebus_connected eq "yes")
  {
	$sms_template[5] = "+";
  }
elsif($adapter_present eq "no" and $ebus_connected eq "no")
  {
	$sms_template[5] = "-";
  }
else
  {
	$sms_template[5] = "<!>";
  }

# значения возвращаемых параметров по умолчанию

# инициализируем массив состояния устройств (ошибок нет)
my @status_array = ("O","O","O","O","O","O","O","O","O");

# инициализируем расшифровку статуса
my $this_notification_message = "";

# счетчик устройств в системе 
# начинается с 1 т.к. без регулятора эта функция не вызывается (т.е. при вызове регулятор уже есть в системе)
my $system_devices_count = 1;

# счетчик устройств чей статус не удалось считать
my $read_error_counter = 0;


# чтение статуса регулятора
# из-за отсутствия ответа от регулятора случаются ситуации (редко) приводящие к уведомлениям об ошибке чтения статуса системы.
# чтобы избежать таких ситуаций при ошибке чтения статуса регулятора он читается повторно через 6 секунд. всего делается 3 попытки чтения
# если все три попытки неудачные то только тогда выводится сообщение об ошибке

# инициализируем переменную с ошибкой регулятора
my $regulator_err_status = "";

# счетчик попыток чтения (только в случае если возвращается сообщение "error")
my $number_of_attempts = 0;

while ($number_of_attempts < 3)
  {
	# читаем текущий статус ошибки регулятора
	$regulator_err_status = &read_equipment_error_status("regulator");	
	
	#$regulator_err_status = 1219; ############
	
	# выходим из цикла если возвращается сообщение НЕ "error"
	last if ($regulator_err_status ne "error");
    
	# ждем 6 секунд для повторения попытки чтения	
	sleep(6);

	# увеличиваем счетчик попыток
	$number_of_attempts +=1;
  }

# если есть код ошибки то добавляем его в расшифровку статуса и устанавливаем флаг ошибки
if ($regulator_err_status =~/^[0-9]+$/)
  {
	# подключаем файл с кодами ошибок регулятора
	eval {require $webserver_root_dir."cgi-bin/db/".$regulator_original_busname."_errcodes.cgi";};

	# если есть расшифровка кода ошибки
	if ($regulator_error_codes{($regulator_err_status*1)} ne "")
	  {
		$regulator_err_status = $regulator_err_status." - <i>".$regulator_error_codes{($regulator_err_status*1)}."</i>";
	  }

	$this_notification_message = $this_notification_message."Ошибка регулятора. Код ошибки: ".$regulator_err_status."\n";	
	$status_array[0] = "E";
	
	$sms_template[6] = "- ".$regulator_err_status;
  }
elsif ($regulator_err_status ne "ok") # ошибка чтения состояния
  {
	$this_notification_message = $this_notification_message."Ошибка чтения состояния регулятора.\n";	
	$status_array[0] = "X";
	$read_error_counter +=1;
	$sms_template[6] = "<!>";
  }
elsif ($regulator_err_status eq "ok")
  {
	$sms_template[6] = "+";
  }

# чтение статуса ошибки основоного теплогенератора (если теплогенератор опознан)
if ($heater_busname ne "")
  {
	# увеличиваем счетчик подключенных устройств
	$system_devices_count +=1;
	
	# читаем текущий статус ошибки котла
	my $heater_err_status = &read_equipment_error_status("heater");

	 # $heater_err_status = 86; ###################

	if ($heater_err_status =~/^[0-9]+$/)
	  {
		# добавляем ошибку в смс
		$sms_template[7] = "- ".$heater_err_status;
		
		# получаем код семейства
		my $heater_series_code = &read_regulator_option("heaterseriescode");
	
		# если артикул опознан
		if ($heater_series_code ne "")
		  {
			# читаем расшифровку кода ошибки (если есть)
			my $err_code_text_description = &get_heater_error_description_by_family_errcode($heater_series_code, $heater_err_status);

			# если есть расшифровка
			if ($err_code_text_description ne "")
			  {
				# добавляем расшифровку кода ошибки
				$heater_err_status = $heater_err_status." - <i>".$err_code_text_description."</i>";
			  }	
		  }
	
		$this_notification_message = $this_notification_message."Ошибка теплогенератора 1: F".$heater_err_status."\n";	
		$status_array[1] = "E";
	  }
	elsif ($heater_err_status ne "ok") # ошибка чтения состояния
	  {
		$this_notification_message = $this_notification_message."Ошибка чтения состояния теплогенератора 1\n";	
		$status_array[1] = "X";
		$read_error_counter +=1;
		$sms_template[7] = "<!>";
	  }
	elsif ($heater_err_status eq "ok")
	  {
		$sms_template[7] = "+";
	  }	  
  }


# далее проверяем коды ошибок теплогенераторов в каскаде
	
for (my $this_rel_addr = 2; $this_rel_addr <= 8; $this_rel_addr+=1)
  {
	# читаем тип теплогенератора из БД (если есть)
	my $heater_series_code = &read_regulator_option("cascade_heater_".$this_rel_addr);

	# если в БД уже есть тип теплогенератора (т.е. он настроен)
	if ($heater_series_code ne "") 
	  {
		# увеличиваем счетчик подключенных устройств
		$system_devices_count +=1;
		
		# инициализируем переменную с ошибкой теплогенератора в каскаде
		my $cascade_heater_err_status = "";
		
		# счетчик попыток чтения (только в случае если возвращается сообщение "error")
		my $this_number_of_attempts = 0;

		while ($this_number_of_attempts < 3)
		  {
			# читаем код ошибки теплогенератора в каскаде
			$cascade_heater_err_status = &read_cascade_heater_error_status($this_rel_addr);
						
			# выходим из цикла если возвращается не пустое значение
			last if ($cascade_heater_err_status ne "");
			
			# ждем 6 секунд для повторения попытки чтения	
			sleep(6);

			# увеличиваем счетчик попыток
			$this_number_of_attempts +=1;
		  }

		# проверяем состояние ошибки теплогенератора в каскаде
		if ($cascade_heater_err_status =~ /^[0-9]+$/) # есть код ошибки теплогенератора 
		  {
			# если артикул опознан
			if ($heater_series_code ne "*supported")
			  {
				# читаем расшифровку кода ошибки (если есть)
				my $err_code_text_description = &get_heater_error_description_by_family_errcode($heater_series_code, $cascade_heater_err_status);
		
				# если есть расшифровка
				if ($err_code_text_description ne "")
				  {
					# добавляем расшифровку кода ошибки
					$cascade_heater_err_status = $cascade_heater_err_status." - <i>".$err_code_text_description."</i>";
				  }		
			  }
			# добавляем текст текущей ошибки
			$this_notification_message = $this_notification_message."Ошибка теплогенератора ".$this_rel_addr.": F".$cascade_heater_err_status."\n";
			$status_array[$this_rel_addr] = "E";
			$sms_template[($this_rel_addr+6)] = "- ".$cascade_heater_err_status;
		  }
		elsif ($cascade_heater_err_status ne "ok") # ошибка чтения состояния теплогенератора
		  {
			# добавляем текст текущей ошибки
			$this_notification_message = $this_notification_message."Ошибка чтения состояния теплогенератора ".$this_rel_addr."\n";
			$status_array[$this_rel_addr] = "X";
			$read_error_counter +=1;
			$sms_template[($this_rel_addr+6)] = "<!>";
		  }
		elsif ($cascade_heater_err_status eq "ok")
		  {
			$sms_template[($this_rel_addr+6)] = "+";
		  }
	  }
  }	
	
# объединяем коды состояния в строку 	
my $status = join("", @status_array);	

# анализируем строку и устанавливаем расшифроку сообщения
if ($status eq "OOOOOOOOO") 
  {
	$this_notification_message = "Система работает нормально";
  }
elsif ($status =~/^(?:O|X){9}$/ and $read_error_counter == $system_devices_count)	
  {
	$this_notification_message = "Не удалось получить статус системы. Проверьте состояние службы EBUSD, соединение между устройством Webcontrol и отопительной системой, а также убедитесь что есть электропитание отопительного оборудования.";
  }

# формируем текст смс
my $sms_text = &prepare_sms_text(@sms_template);

return  $status, $date_stamp.$this_notification_message,$sms_text;

}

#-----------------------------------------------------------------------------------

# функция отправляет SMS сообщения из очереди отправки, и после успешной отправки удаляет сообщение из очереди
# ничего не возвращает
# если в процессе отправки произошли ошибки то сразу выходит

sub send_sms {

# удаляем из очереди сообщения хранящиеся там более заданного кол-ва дней (если, например, у этих сообщений постоянные ошибки при отправке)
$mq_dbh->do("DELETE FROM smsqueue WHERE julianday('now') - julianday(msgdatetime) > ?", undef, $max_sms_queue_life_days) or return;

# далее в цикле по всем смс сообщениям в очереди производим их отправку
$this_sql_error = 0;

my $sth = $mq_dbh->prepare("SELECT msgid, phone, smstext FROM smsqueue ORDER BY msgdatetime") or $this_sql_error=1;
$sth->execute() or $this_sql_error=1;

if ($this_sql_error == 1)
  {
	return;
  }
else
  {
	while(my @row = $sth->fetchrow_array())
	  {
		my $msg_id  = $row[0];
		my $phone   = $row[1];
		my $smstext = $row[2];
		
		# проверяем все ли нужные значения получены
		if ($msg_id =~/^[0-9]+$/ and $phone =~/^[0-9]+$/ and $smstext ne "") 
		  {
			# флаг нахождения номера 
			my $phone_found = 0;
			
			# хэш %sms_numbers сформирован ранее в теле скрипта runbycron
			
			# проверяем разрешен ли текущий номер к отправке
			foreach my $tmp_phone (values %sms_numbers)
			  {
				# если номер то добавляем сообщение в очередь на отправку смс
				if ($tmp_phone eq $phone)
				  {
					# номер найден
					$phone_found = 1;
					last;
				  }
			  }
			
			# если номер найден то пытаемся отправить сообщение
			if ($phone_found == 1)
			  {
				# отправка смс
				my($send_result, $send_error) = &smspilot_api($sms_api_key, "sendsms", $phone, $smstext);
					
				# если отправка прошла успешно 
				if ($send_result ne "" and $send_error eq "")
				  {
					# удаляем сообщение
					eval {$mq_dbh->do("DELETE FROM smsqueue WHERE msgid=?", undef, $msg_id);};
				  }
				
				# задержка в 1с
				sleep(1);
			  }
		  }
	  }
	$sth->finish();
  }

return;

}

# --------------------------------------------------------------------------------

# функция проверяет поступление команд в сообщениях через сервер NTFY
# ищет "самое недавнее" сообщение с командой
# после чего выполняет команду / отправляет текущий статус системы и записывает id последнего сообщения с командой или самого нового сообщения без команды в БД для избежания повторного выполнения команды. 
# возвращает 0 если сообщений с командами не поступало или ошибка, и 1 если поступила хотя бы одна команда

sub process_ntfy_command_requests {

# функции для обслуживания команд специфичных для выбранного регулятора добавляются динамически в тело скрипта из файла _common_subs.cgi для выбранного регулятора

# флаг обработки команды ботом
my $bot_cmd_processed = 0;

# читаем url уведомлений
my $ntfy_url = &read_notifications_option("ntfy_url");

# если полный путь к теме уведомлений неправильный то выходим 
if ($ntfy_url !~/^http(s)?:\/\/([\w-]+\.)+[\w]+\/([\w-]*)$/i) 
  {
	return 0;
  }

$ntfy_url_json = $ntfy_url."/json";

# читаем id последнего сообщения с командой
my $last_msgid_with_cmd = &read_notifications_option("ntfy_last_msgid");

# если id не пустой то добавляем его как фильтр к запросу
if ($last_msgid_with_cmd ne "")
  {
	$ntfy_url_json = $ntfy_url_json."?since=".$last_msgid_with_cmd;
  }

# заголовок авторизации пуст
my $auth_header = "";

# читаем настройки авторизации 
if (&read_notifications_option("ntfy_require_auth") eq "yes")
  {
	# читаем имя пользоватиеля и пароль
	my $ntfy_user  = &read_notifications_option("ntfy_user");
	my $ntfy_pwd   = &read_notifications_option("ntfy_pwd");

	# если имя пользователя и пароль не пустые то формируем авторизационный заголовок
	if ($ntfy_user ne "" and $ntfy_pwd ne "")
	  {
		$auth_header = "--header='Authorization: Basic ".encode_base64($ntfy_user.":".$ntfy_pwd, "")."'";
	  }
  }

# инициализируем ответ
my @msg_data = ();

# делаем запрос (получаем идентификатор сообщения и время размещения)
eval {@msg_data = `sudo wget -q --tries=1 --timeout=$ntfy_timeout_sec --no-check-certificate --output-document - --header='X-Poll:1' $auth_header $ntfy_url_json`;};

# если сообщений нет - то сразу выходим
if (scalar @msg_data == 0)
  {
	return 0;
  }

# идентификатор сообщения с командой
my $cmd_msg_id = "";
my $cmd_name = "";
my $cmd_text = "";
my $newest_regular_msgid = "";
my $newest_regular_msgid_found = 0;

# читаем все полученные данные с конца
while (@msg_data) 
  {
	# Извлекаем последний элемент
	my $line = pop @msg_data; 
	
	# команда короткая - сразу отбрасывем длинные строки
	#next if (length($line) > 512) 

	# делаем из строки json объект и читаем его поля
	my $data_structure;
	my $message = "";
	my $msgid = "";

	# превращаем json в структуру данных
	eval {$data_structure = decode_json($line);} or next; 

	# получаем текст сообщения
	eval {$message = $data_structure->{message}; $msgid = $data_structure->{id};} or next;

	# пропускаем строку с пустым сообщением
	next if ($message eq "" or $msgid eq "");
	
	# В нижний регистр
	$message = lc($message);          
	
	# Удаляем все переносы строк
	$message =~ s/[\r\n]+//g;        
	
	# Удаляем пробелы в начале и в конце
	$message =~ s/^\s+|\s+$//g;      
	
	# Заменяем группы пробелов на один
	$message =~ s/\s+/ /g;           

	# преобразуем возвращаемый текст в кодировку 1251
	$message = encode('Windows-1251', $message);

	# ищем текст команд в том тексте что отправлен боту
	my $found_bot_cmd = &find_bot_command($message); 
	
	# если найдена команда боту
	if ($found_bot_cmd ne "")
	  {
		# преобразуем возвращаемый текст в кодировку 1251
		$cmd_msg_id = encode('Windows-1251', $msgid);
		$cmd_name = $found_bot_cmd;
		$cmd_text = $message;
	
        undef @msg_data;   
        last;   
	  }
	 elsif (!$newest_regular_msgid_found)
	  {
		$newest_regular_msgid_found = 1;
		$newest_regular_msgid = encode('Windows-1251', $msgid);
	  }
  }

# если найдена команда - надо выполнить ее
if ($cmd_msg_id ne "")
  {
	# текст возвращаемый командой
	$command_processed_return_text = "При выполнении команды произошла внутренняя ошибка";

	# команда "статус" обрабатывается особенно
	if ($cmd_name eq "status") 
	  {
		# функция чтения статуса должна называться [generate_system_status_text_for_tlgbot] и находится в common_subs.cgi специфичном для данного регулятора 
		eval {$command_processed_return_text = &generate_system_status_text_for_tlgbot;};
	  }
	else
	  {
		# создаем название ф-ции для выполнения
		$func_name = "run_bot_cmd_".$cmd_name;
					
		# пытаемся выполнить функцию для обработки данной команды 
		eval {($command_processed_return_text, undef) = &$func_name($cmd_text);};
	  }

	# убираем markdown в зависимости от настроек
	$command_processed_return_text = &markdown_convert($command_processed_return_text, &read_notifications_option("ntfy_format_text"));	
	
	# отправка сообщения
	# если сообщение большое(вывод справки), то разбиваем его на несколько сообщений
				
	# готовим заголовки
	
	# по умолчанию отправка email не требуется
	my $email_header = "";

	# получаем адрес email из настроек
	my $email = &read_notifications_option("ntfy_email");

	# если email правильный то формируем соответствующий заголовок
	if ($email =~ /^[a-z0-9._+-]+@[a-z0-9.-]+\.[a-z]{2,63}$/i)
	  {
		$email_header = "--header='X-Email: ".$email."'";    
	  }

	# заголовок приоритета
	my $priority_header = "";

	# читаем приоритет
	my $priority_level = &read_notifications_option("ntfy_priority");

	if ($priority_level !~/^(3|4|5)$/)
	  {
		$priority_level = 4;
	  }

	$priority_header =  "--header='Priority: ".$priority_level."'";

	# заголовок включения условного форматирования
	my $markdown_header = "--header='X-Markdown: 1'";
	
	# макс. размер сообщения (байт/символов)
	my $max_message_size = 2000;
	
	# разбиваем массив на части с макс. размером 2000 символов (старается разделить по пустой строке, если не получается то жестко) 
	my @msg_to_send = &split_text_by_paragraphs($command_processed_return_text, $max_message_size); 
	
	# определяем количество сообщений
	my $number_of_parts = @msg_to_send;
	
	# счетчик частей
	my $parts_count = $number_of_parts;
	
	# отправляем результат разбивки в обратном порядке
	foreach my $this_message_text (reverse @msg_to_send)
		 {
			$part_designation = "";
			
			# если текст разбивается на несколько сообщений
			if ($number_of_parts > 1)
			  {
				$part_designation = " ($parts_count из $number_of_parts)";
			  }
			
			$parts_count -= 1;
			
			# тема сообщения
			my $title_header = "--header=".&escape_bash(decode('Windows-1251', "Title: Уведомления Webcontrol$part_designation"));
			
			# перекодируем текст уведомления из кодировки 1251 в кодировку (UTF-8)  
			my $text_to_send = "--post-data=".&escape_bash(decode('Windows-1251', $this_message_text)); 

			# инициализируем ответ
			my $json_reply = "";
			
			# делаем запрос
			eval {$json_reply =`sudo wget -q --tries=1 --timeout=$ntfy_timeout_sec --no-check-certificate --output-document - $auth_header $priority_header $email_header $markdown_header $title_header $text_to_send $ntfy_url`;};

			if ($json_reply ne "")
			  {
				my $data_structure;
				my $this_msgid = "";

				# превращаем json в структуру данных
				eval {$data_structure = decode_json($json_reply);} or return ""; 

				# проверка наличия определенных ключей

				# проверяем наличие ошибки
				eval {$this_msgid = $data_structure->{id};};

				# преобразуем возвращаемый текст в кодировку 1251
				$this_msgid = encode('Windows-1251', $this_msgid);
				
				# сохраняем msgid ответа в БД (от него будет начинатся поиск при следующем запуске cron
				if ($this_msgid ne "")
				  {
					$cmd_msg_id = $this_msgid;
				  }
				
				# задержка
				sleep (1);  
			  }
		 }

	# выставояем флаг обработанной команды
	$bot_cmd_processed = 1;
  }
else
  {
	# если сообщение с командой не найдено, то присваиваем идентификатор от самого нового найденного сообщения без команды
	$cmd_msg_id = $newest_regular_msgid;
  }

# записываем id сообщения с командой в БД если он не пустой
if ($cmd_msg_id ne "")
  {
	eval{$dbh->do("INSERT OR REPLACE INTO notifications (optname,optvalue) VALUES ('ntfy_last_msgid',?)", undef, $cmd_msg_id);};
  }

return $bot_cmd_processed;

}

#-----------------------------------------------------------------------------------

sub split_text_by_paragraphs {
    
	# Принимаем текст и максимальный размер части (в байтах/символах)
    my ($text, $max_size) = @_;
    
    # Массив, куда будем складывать готовые части
	my @parts;           
    
	# Буфер (накопитель) для текущей части
	my $current_chunk = "";

    # Разрезаем весь текст на блоки по пустой строке (\n\n)
    # Используем (?<=\n\n), чтобы сами пустые строки остались внутри блоков
    my @paragraphs = split /(?<=\n\n)/, $text;

    foreach my $para (@paragraphs)
	  {
        
        # СИТУАЦИЯ 1: Один абзац сам по себе длиннее, чем разрешенный лимит
        if (length($para) > $max_size)
		  {
            # Если в буфере уже что-то лежало до этого абзаца — сохраняем это в результат
            push @parts, $current_chunk if $current_chunk;
            
            # Режем этот гигантский абзац на куски строго по $max_size
            # /.{1,$max_size}/gs — берет от 1 до $max_size любых символов (включая переносы строк)
            push @parts, ( $para =~ /.{1,$max_size}/gs );
            
            # Очищаем буфер, так как всё только что "выбросили" в массив @parts
            $current_chunk = "";
          }
        elsif (length($current_chunk.$para) <= $max_size) # СИТУАЦИЯ 2: Текущий абзац влезает в буфер вместе с тем, что там уже есть
		  {
            # Просто приклеиваем абзац к текущему накопителю
            $current_chunk .= $para;
          }
         else # СИТУАЦИЯ 3: Абзац нормальный, но вместе с буфером он превышает лимит
		  {
            # Сохраняем то, что накопили в буфере, как готовую часть
            push @parts, $current_chunk;
            
            # Начинаем новый накопитель (буфер) прямо с этого абзаца
            $current_chunk = $para;
          }
      }

    # ВАЖНО: После цикла в буфере может остаться последний "хвост" текста
    # Если он не пустой — добавляем его в финальный массив
    push @parts, $current_chunk if $current_chunk ne "";

    # Возвращаем список всех нарезанных частей
	return @parts;
}

#-----------------------------------------------------------------------------------

# функция отправляет уведомления через сервер NTFY и после успешной отправки удаляет сообщение из очереди
# ничего не возвращает
# если в процессе отправки произошли ошибки то сразу выходит

sub send_ntfy_notifications {

# удаляем из очереди сообщения хранящиеся там более заданного кол-ва дней (если, например, у этих сообщений постоянные ошибки при отправке)
$mq_dbh->do("DELETE FROM ntfyqueue WHERE julianday('now') - julianday(msgdatetime) > ?", undef, $max_ntfy_queue_life_days) or return;

# формируем хэш с сообщениями на отправку
my %messages_to_send = ();

# далее читаем все сообщениям в очереди
my $this_sql_error = 0;

my $sth = $mq_dbh->prepare("SELECT msgid, message FROM ntfyqueue ORDER BY msgdatetime") or $this_sql_error=1;
$sth->execute() or $this_sql_error=1;

if ($this_sql_error == 1)
  {
	return;
  }
else
  {
	while(my @row = $sth->fetchrow_array())
	  {
		my $msg_id  = $row[0];
		my $message = $row[1];
		
		# проверяем все ли нужные значения получены
		if ($msg_id =~/^[0-9]+$/ and $message ne "") 
		  {
			# заполняем хэш (читаем из БД UTF-8 и перекодируем в 1251)
			$messages_to_send{$msg_id} = encode('Windows-1251', $message);
		  }
	  }
	$sth->finish();
  }



# проверяем размер хэша (если пустой то выходим)
if (keys %messages_to_send == 0)
  {
	return;
  }

# читаем и формируем настройки для отправки сообщения через NTFY сервер  
# готовим заголовки

# читаем url уведомлений
my $ntfy_url = &read_notifications_option("ntfy_url");

# если полный путь к теме уведомлений неправильный то выходим 
if ($ntfy_url !~/^http(s)?:\/\/([\w-]+\.)+[\w]+\/([\w-]*)$/i) 
  {
	return;
  }

# по умолчанию отправка email не требуется
my $email_header = "";

# получаем адрес email из настроек
my $email = &read_notifications_option("ntfy_email");

# если email правильный то формируем соответствующий заголовок
if ($email =~ /^[a-z0-9._+-]+@[a-z0-9.-]+\.[a-z]{2,63}$/i)
  {
	$email_header = "--header='X-Email: ".$email."'";    
  }

# заголовок авторизации пуст
my $auth_header = "";

# читаем настройки авторизации 
if (&read_notifications_option("ntfy_require_auth") eq "yes")
  {
	# читаем имя пользоватиеля и пароль
	my $ntfy_user  = &read_notifications_option("ntfy_user");
	my $ntfy_pwd   = &read_notifications_option("ntfy_pwd");

	# если имя пользователя и пароль не пустые то формируем авторизационный заголовок
	if ($ntfy_user ne "" and $ntfy_pwd ne "")
	  {
		$auth_header = "--header='Authorization: Basic ".encode_base64($ntfy_user.":".$ntfy_pwd, "")."'";
	  }
  }

# заголовок приоритета
my $priority_header = "";

# читаем приоритет
my $priority_level = &read_notifications_option("ntfy_priority");

if ($priority_level !~/^(3|4|5)$/)
  {
	$priority_level = 4;
  }

$priority_header = "--header='Priority: ".$priority_level."'";

# заголовок включения условного форматирования
my $markdown_header = "--header='X-Markdown: 1'";

# тема сообщения
my $title_header = "--header=".&escape_bash(decode('Windows-1251', "Title: Уведомления Webcontrol"));

# читаем настройки форматирования
my $mardown_enable = &read_notifications_option("ntfy_format_text");

# далее в цикле отправляем сообщения
foreach my $this_msgid (sort { $a <=> $b } keys %messages_to_send)
 {
	# убираем markdown в зависимости от настроек
	my $message = &markdown_convert($messages_to_send{$this_msgid}, $mardown_enable);	
	
	# перекодируем текст уведомления из кодировки 1251 в кодировку (UTF-8)  
	my $text_to_send = "--post-data=".&escape_bash(decode('Windows-1251', $message)); 

	# инициализируем ответ
	my $json_reply = "";

	# делаем запрос
	eval {$json_reply =`sudo wget -q --tries=1 --timeout=$ntfy_timeout_sec --no-check-certificate --output-document - $auth_header $priority_header $email_header $markdown_header $title_header $text_to_send $ntfy_url`;};

	if ($json_reply ne "")
	  {
		my $data_structure;
		my $msgid_recieved = "";

		# превращаем json в структуру данных
		eval {$data_structure = decode_json($json_reply);} or next; 

		# проверка наличия определенных ключей

		# проверяем наличие ошибки
		eval {$msgid_recieved = $data_structure->{id};} or next ;

		# преобразуем возвращаемый текст в кодировку 1251
		$msgid_recieved = encode('Windows-1251', $msgid_recieved);
		
		# если msgid не пустой то это говорит об успешной отправке - удаляем эту запись  из БД
		if ($msgid_recieved ne "")
		  {
			# удаляем сообщение из БД как успешно отправленное
			eval {$mq_dbh->do("DELETE FROM ntfyqueue WHERE msgid=?", undef, $this_msgid);};
		  }
		
		# задержка
		sleep (1);  
	  }
 }

return;

}

# --------------------------------------------------------------------------------
