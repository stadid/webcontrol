# скрипт обеспечивающий все настройки системы
# весть html выводится в переменную $action_output

# подключаем нужные модули
use Digest::HMAC_MD5 qw(hmac_md5_hex);
use Encode;
use Text::Wrap;
use URI::Escape;

# поверяем не находимся ли мы в ознакомительном режиме
&check_eval_limitations;

# если мы в ознакомительном режиме, но адаптер или шина не подключены - то выходим из ознакомительного режима
if ($eval_limitation == 1)
  {
	# проверяем подключен ли адаптер и есть ли сигнал в шине
	my ($adapter_present, $ebus_connected) = &check_ebus_adapter_present_connected_to_ebus;

	if ($adapter_present ne "yes" or $ebus_connected ne "yes")
	  {
		$eval_limitation = 0;
	  }

	# если регулятор не выбран, то ограничения не включаются 
	if ((&read_regulator_option("circuitname")) eq "" or (&read_regulator_option("cgifilename")) eq "")
	  {
		$eval_limitation = 0;
	  }
  }

# сначала идет обработка различных действий по настройке
# если действие не выбрано то выводим главное меню по настройке


if ($this_todo eq "users") ###### управление пользователями ######
  {
    # проверяем права пользователя
    if ($permissions_level == 2)
      {
        ### если происходит удаление пользователя ###
        if ($query->url_param('deleteuser') =~/^[0-9]+$/ and $query->url_param('confdelete') =~/^[a-f0-9]+$/)
          {
            # получаем имя пользователя по его id
            my $delete_username = (&get_userdetails_by_userid($query->url_param('deleteuser')))[0];

            if ($delete_username ne "" and $delete_username ne $default_user and $query->url_param('confdelete') eq hmac_md5_hex($CUID.$delete_username))
              {
                my $delete_userid = $query->url_param('deleteuser');

				# удаляем пользователя
				$dbh->do("DELETE FROM users WHERE userid = ?", undef, $delete_userid);
              }
          }

        ### если происходит добавление нового пользователя ###
        if ($this_subaction eq "adduser")
          {
            # инициализируем сообщение об ошибке
			$err_message = "";

			# проверяем формат имени пользователя и пароля
			if ($query->param('newusername') =~/^[A-Za-z0-9_]{$min_username_length,$max_username_length}$/)
			  {
				if ($query->param('newpassword') =~/^[A-Za-z0-9]{$min_pwd_length,$max_pwd_length}$/)     
				  {
					if ($query->param('newpassword') eq $query->param('newpasswordcheck'))     
					  {
						# все проверки формата прошли - добавляем пользователя
						my $new_username = lc(scalar $query->param('newusername'));
						my $new_password = $query->param('newpassword');
					  
						my $sql_error = 0;

						# добавляем пользователя в БД (если нет с таким именем и не превышен лимит)						
						my $rows_affected = $dbh->do("INSERT INTO users (username, password, permissions) SELECT ?, ?, 0 WHERE NOT EXISTS(SELECT 1 FROM users WHERE LOWER(username) = LOWER(?)) AND (SELECT COUNT(userid) FROM users) < CAST(? AS INTEGER)", undef, $new_username, $new_password, $new_username, $max_users) or $sql_error = 1;

						if ($sql_error == 1)
						  {
							$err_message = "ошибка при добавлении нового пользователя";
						  }
						elsif ($rows_affected == 0)
						  {
							# выясняем причину, почему вставка не произошла (достигнут лимит или дубликат имени)
							my $current_user_cnt = &get_number_of_users;
							
							if ($current_user_cnt eq "")
							  {
								$err_message = "невозможно добавить нового пользователя";
							  }
							elsif (($current_user_cnt*1) >= $max_users)
							  {
								$err_message = "достигнуто максимально разрешенное количество пользователей";
							  }
							else
							  {
								$err_message = "пользователь с таким именем уже существует";
							  }
						  }
					  }
					else
					  {
						$err_message="введенные пароли не совпадают";
					  }
				  }
				else
				  {
					$err_message="неверный формат пароля";
				  }
			  }
			else
			  {
				$err_message="неверный формат имени пользователя";
			  }
		  }
		 

        # если вызывается страница добавления пользователя или мы в режиме добавления пользователя, но произошла ошибка
		if (($this_subaction eq "adduser" and $err_message ne "") or $this_subaction eq "showadduser")
		  {
             # тогда показываем страницу добавления пользователя
             $action_output = join("",&ssi_include($page_templates_dir."settings_manage_users_add_user.html")); 
		  }
		elsif ($this_subaction eq "edituser" and &check_userid_present(scalar $query->param('edituserid')) == 1) # если происходит редактирование пользователя (POST - запрос)
		  {
            # получаем имя редактируемого пользователя
			my $this_edituser_name = (&get_userdetails_by_userid(scalar $query->param('edituserid')))[0];

			# проверяем контрольный текст чтобы убедиться что запрос правильный
            if ($query->param('confedit') eq hmac_md5_hex($CUID.$this_edituser_name))
			  { 
			    # смена уровня доступа невозможна для системного пользователя и для текущего залогиненого пользователя 
			    if ($this_edituser_name ne "" and $this_edituser_name ne $default_user and $query->param('edituserid') ne $CUID and $query->param('user_permissions_level') =~/^(0|1|2)$/) 
				  {
					my $new_permissions_level = $query->param('user_permissions_level');
					my $edituser_id = $query->param('edituserid');
					
					# собственно обновляем уровень доступа пользователя
					$dbh->do("UPDATE users SET permissions = ? WHERE userid = ?", undef, $new_permissions_level, $edituser_id);
				  }

                
				# включение и выключение процедуры физического восстановления пароля только в случае если это системный пользователь 
				if ($this_edituser_name ne "" and $this_edituser_name eq $default_user) 
				  {
					# изменение настроек опции физического восстановления пароля
					if ($query->param('hardware_pwd_recovery_enabled') eq "yes")
					  {
						# добавляем или обновляем состояния опции
						$dbh->do("INSERT OR REPLACE INTO notifications (optname,optvalue) VALUES ('hardware_pwd_recovery_enabled','yes')");
					  }  
					else
					  {
						# удаляем строку из таблицы опций
						$dbh->do("DELETE FROM notifications WHERE optname = 'hardware_pwd_recovery_enabled'");
					  
						# удаляем метку времени начала операции восстановления
						$dbh->do("DELETE FROM notifications WHERE optname = 'hardware_pwd_recovery_token_timestamp'");
					  }
				  }
				
				
				# смена пароля
				if ($query->param('newpassword') ne "")
				  {
					# css класс по умолчанию для диагностического сообщения
					$diag_class = "class='errtext'";

					if ($query->param('newpassword') =~/^[A-Za-z0-9]{$min_pwd_length,$max_pwd_length}$/)     
					  {
						if ($query->param('newpassword') eq $query->param('newpasswordcheck'))     
						  {
							if ($query->param('newpassword') ne (&get_userdetails_by_userid(scalar $query->param('edituserid')))[1])	
							  {	
								# все проверки формата прошли - обновляем пароль
								
								my $new_password = $query->param('newpassword');
								my $edituser_id = $query->param('edituserid');

								# вместе с новым паролем создаем и записываем рандомный token ссессии для обновляемого пользователя что приводит к провалу проверки его cookie на валиднось = выход из системы
								my $session_token = &generate_rnd_string(16);

								my $this_sql_error=0;
										  
								my $sth = $dbh->do("UPDATE users SET password = ?, token = ? WHERE userid = ?", undef, $new_password, $session_token, $edituser_id) or $this_sql_error = 1;

								# если обновление БД прошло успешно 
								if ($this_sql_error == 0 and $sth > 0)
								  {
									# если смена пароля происходила у текущего пользователя, то выводим ему страницу входа
									if ($edituser_id == $CUID)
									  {
										# если меняется пароль у залогиненного системного пользователя
										if ($edituser_id == &get_userid_by_username($default_user)) 
										  {
											# генерируем ключ для восстановления пароля
											local $password_recover_key = uc(hmac_md5_hex((&get_userdetails_by_userid($edituser_id))[4].$new_password));

											# выводим страницу о возможности входа
											&show_page($page_templates_dir."setpwd_success.html");
										  }
										else # для залогиневшегося обчного пользователя просто показываем страницу входа
										  {
											# показываем страницу входа               
											&show_page($page_templates_dir."login.html");  
										  }
										
										&sql_disconnect;
										exit;
									  }
									else # пользователь, которому сменили пароль - не текущий 
									  {
										$diag_class = "class='oktext'";
										$diag_message="пароль успешно изменен";
									  }
								  }
								else
								  {
									# показываем страницу ошибки БД            
									$diag_message="ошибка БД при обновлении данных пользователя";
								  }  
							  }
							else
							  {
								$diag_message="новый пароль совпадает с текущим!";
							  }
						  }
						else
						  {
							$diag_message="введенные пароли не совпадают";
						  }
					  }
					else
					  {
						$diag_message="неверный формат пароля";
					  }
				  }
              }

			# выводим страницу редактирования пользователя
			$action_output = &generate_user_edit_page_html(scalar $query->param('edituserid'));
		  }
        elsif ($query->url_param('edituser') =~/^[0-9]+$/ and &check_userid_present($query->url_param('edituser')) == 1)   # если запрошен вывод страницы редактирования пользователя
		  {
            # показываем страницу редактирования пользователя
            $action_output = &generate_user_edit_page_html($query->url_param('edituser'));
  		  }
		else # если ничего не совпало то показываем список пользователей
          {
            # читаем кол-во пользователей
			local $show_userscnt = &get_number_of_users;
			
			# выключаем кнопку добавления нового пользователя если кол-во пользователей больше макс разрешенного значения или при определении кол-ва пользователей произошла ошибка
			local $disable_add_user = "";

			if ($show_userscnt eq "" or ($show_userscnt ne "" and ($show_userscnt*1) >= $max_users))
			  {
				$disable_add_user = " disabled";
			  }
			
			# создаем html  списка пользователей системы
            $users_strings_html = &generate_users_list;

            # выводим html страницы
            $action_output = join("",&ssi_include($page_templates_dir."settings_manage_users.html")); 
          }
      }
    else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
elsif ($this_todo eq "ebusdiag") ###### диагностика работы шины EBUS ######
  {
	# инициализируем переменные
    local $one_more = "";
    local $scan_start_result = "<p>Если устройства, подключенные к шине E-BUS не отображаются при диагностике, Вы можете принудительно запустить поиск устройств.</p>";
	local $ebus_status = "<p>Просмотр текущего состояния шины E-BUS и подключенных к шине устройств</p>";  


	# если запускается диагностика шины
	if ($query->param('subaction') eq "rundiag")
     {
		$ebus_status = &ebusctl("i");
		$one_more = " еще раз";
		
		if ($ebus_status eq "")
         {
		   $ebus_status ="<p class='errtext'><small>Невозможно подключиться к ebusd. Проверьте соединение с ebusd, а также <a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=ebusdconfigedit&rnd=$rnd'>работает ли соответствующая служба</a>.</small></p>";
		 }
		elsif ($ebus_status eq "ERR: no signal\x{0a}")
		 {
			$ebus_status ="<p class='errtext'><small>Нет подключения к шине E-BUS. Проверьте соединение шины с Вашим оборудованием.</small></p>";
		 }
		else 
         {
			# добавляем в вывод диагностики в понятной форме состояние адаптера и шины
			
			# проверяем подключен ли адаптер и есть ли сигнал в шине
			my ($adapter_present, $ebus_connected) = &check_ebus_adapter_present_connected_to_ebus;
			
			# добавляем разделитель
			$ebus_status = "<br>".$ebus_status;
			
			# вывод диагностики в зависимости от наличия подключения по шине 
			if ($ebus_connected eq "yes")
			  {
				$ebus_status = "<span class='oktext'><strong>соединение по шине E-BUS установлено</strong></span><br>".$ebus_status;
			  }
			elsif ($ebus_connected eq "no")
			  {
				$ebus_status = "<span class='errtext'><strong>отсутствует соединение по шине E-BUS</strong></span><br>".$ebus_status;
			  }
			else
			  {
				$ebus_status = "<span class='errtext'><strong>не удалось определить состояние подключения по шине E-BUS</strong></span><br>".$ebus_status;
			  }

	
			# вывод диагностики в зависимости от состояния адаптера 
			if ($adapter_present eq "yes")
			  {
				$ebus_status = "<span class='oktext'><strong>E-BUS адаптер подключен</strong></span><br>".$ebus_status;
			  }
			elsif ($adapter_present eq "no")
			  {
				$ebus_status = "<span class='errtext'><strong>не обнаружен E-BUS адаптер</strong></span><br>".$ebus_status;
			  }
			else
			  {
				$ebus_status = "<span class='errtext'><strong>не удалось определить подключение E-BUS адаптера</strong></span><br>".$ebus_status;
			  }
		
			
			# если ошибки соединения нет - добавляем результаты сканирования
			my $scan_result = &ebusctl("scan result");
			
			# убираем символы которые могут повредить вывод HTML
			$scan_result =~ s/</&lt;/g;
			$scan_result =~ s/>/&gt;/g;
	
			# добавляем результаты сканирования
			$ebus_status = $ebus_status."<br>".$scan_result;

			# превращаем {0a} в <BR>
			$ebus_status =~s /\x{0a}/<br>/g;
            
			# делаем текст статуса маленьким
			$ebus_status = "<p><small>".$ebus_status."</small></p>";
		 }
	 }
	

	# если запускается сканирование шины (поиск устройств)
	if ($query->param('subaction') eq "runscan")
     {
        # запуск сканирования
		my $scan_status = &ebusctl("scan");
		
		# убираем {0a}
		$scan_status =~s /\x{0a}//g;
		
		# разный вывод в зависимости от ответа
		if ($scan_status eq "")
          {
		   $scan_start_result ="<p class='errtext'>Невозможно подключиться к Ebusd.</p>";
		  }
		elsif ($scan_status eq "ERR: no signal")
		  {
			$scan_start_result ="<p class='errtext'>Нет подключения к шине E-BUS.</p>";
		  }
		elsif ($scan_status eq "done")
		  {
			$scan_start_result = "<p class='oktext'>Начато сканирование. Обычно оно длится 10-30 секунд. Попробуйте запустить диагностику по истечению этого времени.</p>";
		  }
		elsif ($scan_status eq "ERR: scan already running")
		  {
			$scan_start_result = "<p class='errtext'>Сканироваине в процессе. Обычно оно длится 10-30 секунд. Попробуйте запустить диагностику по истечению этого времени.</p>";
		  }
		else
		  {
			$scan_start_result = "<p class='errtext'>Ошибка при запуске сканирования.</p>";
		  }
	 }
	
	# выводим страницу диагностики шины EBUS
	$action_output = join("",&ssi_include($page_templates_dir."settings_ebusdiag.html"));
  }
elsif ($this_todo eq "ebussetregulatorandopts") ###### выбор модели регулятора и настройка дополнительных параметров ######
  {
	# проверяем права пользователя
    if ($permissions_level == 2)
      {
		# проверяем подключен ли адаптер и есть ли сигнал в шине
		my ($adapter_present, $ebus_connected) = &check_ebus_adapter_present_connected_to_ebus;

		if ($adapter_present eq "yes" and $ebus_connected eq "yes")
		  {
		    # инициализируем сообщения и надписи на странице (для случая - регулятор не выбран)
			local $button_text = "поиск оборудования";
			local $regulator_status_html = "<p class ='errtext'>оборудование не выбрано</p>";
			local $regulator_options_html = "<p class ='errtext'>необходимо сначала выбрать оборудование</p>";
			local $regulator_subaction = "setupregulator";
			local $conf_js = $form_pageloader_js;
			local $extraclass = "";
			local $scan_hint = "<p><small>Если оборудование не найдено, можно попробовать принудительно запустить сканирование устройств подключеных к E-BUS шине в разделе <a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=ebusdiag&rnd=$rnd'><strong>диагностика&nbsp;работы</strong></a>.</small></p>";
			local $cascade_setup_link = "";

			# диагностика успешного обнаружения теплогенератора пустая
			my $heater_status_html = "";

			# проверяем, выбран ли регулятор (для действий)
			my $regulator_cgifilename = &read_regulator_option("cgifilename");

			if ($regulator_cgifilename ne "") # регулятор выбран 
			  {
				# если действие - удаление регулятора
				if ($query->param('subaction') eq "deleteregulator")
				  {
					# удаляем все записи из таблицы regulator
					$dbh->do("DELETE FROM regulator");
				  
					# удаляем все записи из таблицы userparams
					$dbh->do("DELETE FROM userparams");
				 
					# удаляем все записи из таблицы narodmon
					$dbh->do("DELETE FROM narodmon");
					
					# удаляем разрешающую запись из БД
					$dbh->do("DELETE FROM notifications WHERE optname = 'narodmon_enabled'");
					
					# удаляем строку из таблицы с данными о порте gpio адаптера
					$dbh->do("DELETE FROM notifications WHERE optname = 'usb_gpio_extender_port_number'");
					
					# удаляем все записи из таблицы настроек действий внешнего контакта
					$dbh->do("DELETE FROM extcontact");
					
					# удаляем настройки самих действий выполняемых при замыкании / размыкании внешнего контакта
					$dbh->do("DELETE FROM prcfnstor");

					# перезапускаем ebusd (т.к. он кэширует данные найденных по шите устройств)
					eval {`sudo systemctl restart ebusd 2>&1`;};

					# выключаем ограничения т.к. регулятор удален 
					$eval_limitation = 0;
				  }

				# если действие - сохранение / изменение доступных для регулятора опций
				if ($query->param('subaction') eq "saveopts" and -e $regulator_cgi_dir.$regulator_cgifilename."_settings.cgi")
				  {
					# если присутствует файл с кодом обработки сохранения настроек для регулятора то подключаем его
					eval {require $regulator_cgi_dir.$regulator_cgifilename."_settings.cgi";};
					if ($@) {warn $@;} # если ошибка то пишем в лог
				  }
			  }
			else # регулятор не выбран
			  {
				# если идет поиск и выбор поддерживаемого регулятора
				if ($query->param('subaction') eq "setupregulator")
				  {
					# ищем поддерживаемый регулятор
				
					# запуск сканирования
					my $raw_data = &ebusctl("i");
			
					if ($raw_data eq "")
					 {
					   $regulator_status_html ="<p class='errtext'>Невозможно подключиться к ebusd.</p>";
					 }
					elsif ($raw_data eq "ERR: no signal\x{0a}")
					 {
					   $regulator_status_html ="<p class='errtext'>Нет подключения к шине E-BUS.</p>";
					 }
					else
					 {
						$regulator_status_html = "<p class='errtext'>поддерживаемое оборудование не найдено</p>";
						
						# читаем статус процесса сканирования и выводим предупреждение 
						if (&ebusctl("scan status") !~/finished/)
						  {
							$regulator_status_html = "<p class='errtext'>процесс сканирования не завершен<br>(повторите поиск через 15-30 секунд.)</p>";
						  }
		
						# загоняем каждую строку ответа в массив
						my @raw_data_array = split(/\x{0a}/, $raw_data);


						# инициализируем идентификатор и имя регулятора
						my $regulator_id = "";
						my $regulator_curcuit_name = "";

						# инициализируем имя теплогенератора
						my $heater_curcuit_name = "";
						my $heater_address = "";

						# далее в цикле ищем идентификаторы оборудования и имена устройств
						foreach my $string (@raw_data_array)
							{
								# ищем по шаблону строку о найденном оборудовании
								if ($string =~ /address (.{2}):.+ID=([a-zA-Z0-9]{5});.+loaded.+\.([a-zA-Z0-9]{1,})\.csv/) #  .+ID=([a-zA-Z0-9]{5});.+loaded.+\.([[a-zA-Z0-9]{1,})\.csv
								  {
									# если подходящая строка найдена то ищем соответствующий исполняемый файл c именем как найденный id
									my $found_address = $1;	
									my $found_id = lc($2);							  
									my $found_circuit_name = lc($3);
									
									# поиск регулятора
									if (-e $regulator_cgi_dir.$found_id.".cgi" and $regulator_id eq "")
									  {
										# найден поддерживаемый регулятор 
										$regulator_id = $found_id;
										$regulator_curcuit_name = $found_circuit_name;
									  }

									# поиск опознанного отопительного агрегата
									if ($found_id ne "" and $found_circuit_name =~ /(bai|ehp|hmu)/)
									  {
										$heater_curcuit_name = $found_circuit_name;
										$heater_address = $found_address;
									  }
								  }
							}

						# если поддерживаемый регулятор найден то записываем его данные в таблицу regulator
						# если записи с таким же optname уже существуют то ничего не записываем
						if ($regulator_curcuit_name ne "" and $regulator_id ne "")
						  {
							# собственно запись в БД						
							$dbh->do("INSERT INTO regulator (optname, optvalue) SELECT 'circuitname', ? WHERE NOT EXISTS(SELECT 1 FROM regulator WHERE optname = 'circuitname')", undef, $regulator_curcuit_name);
							$dbh->do("INSERT INTO regulator (optname, optvalue) SELECT 'cgifilename', ? WHERE NOT EXISTS(SELECT 1 FROM regulator WHERE optname = 'cgifilename')", undef, $regulator_id);

							# поскольку мы только что добавили регулятор то проводим проверку на лицензию (ключ может уже присутствовать)
							&check_eval_limitations;
						  
							# если найден поддерживаемый отопительный агрегат то записываем его circuitname в БД
							if ($heater_curcuit_name ne "")
							  {
								# собственно запись в БД								
								$dbh->do("INSERT INTO regulator (optname, optvalue) SELECT 'heatercircuitname', ? WHERE NOT EXISTS(SELECT 1 FROM regulator WHERE optname = 'heatercircuitname')", undef, $heater_curcuit_name);

								# пишем артикул теплогенератора
								if ($heater_address ne "")
								  {
									# определение серийника и артикула теплогенератора
									my @heater_info =  split(/;/,&return_empty_on_error(&ebusctl("scan ".$heater_address)));
								  
									my $heater_article = $heater_info[8];
									
									if ($heater_article ne "")
									  {
										# подключаем хэш с базой данных по артикулам
										eval {require "./db/main_devices_database.cgi";};

										# проверяем артикул по базе артикулов
										my ($heater_series_code, $heater_model) = split(/;/, $article_number{$heater_article});
										
										if ($heater_series_code ne "" and  $heater_model ne "")
										  {
											# собственно запись в БД кода серии котла											
											$dbh->do("INSERT INTO regulator (optname, optvalue) SELECT 'heaterseriescode', ? WHERE NOT EXISTS(SELECT 1 FROM regulator WHERE optname = 'heaterseriescode')", undef, $heater_series_code);

											# собственно запись в БД модели котла											
											$dbh->do("INSERT INTO regulator (optname, optvalue) SELECT 'heatermodel', ? WHERE NOT EXISTS(SELECT 1 FROM regulator WHERE optname = 'heatermodel')", undef, $series_name{$heater_series_code}." ".$heater_model);
										  }
									  }
								  }	  
							  }
						  }
					 }   
				  }
			  }

			# после завершения всех действий показываем HTML по результатам этих действий
	 
	 
			# заново проверяем, выбран ли регулятор
			$regulator_cgifilename = &read_regulator_option("cgifilename");

			# флаг необходимости создать выпадающий список семейств теплогенераторов
			my $create_heater_series_selecton = 0;
			
			# проверяем найден ли поддерживаемый теплогенератор
			if (&read_regulator_option("heatercircuitname") ne "")
			  {
				# получаем модель теплогенератора
				my $heater_model = &read_regulator_option("heatermodel");
				
				# если артикул опознан
				if ($heater_model ne "")
				  {
					$heater_status_html = "<br><strong>$heater_model</strong>";
				  }
				else
				  {
					# выставляем сообщение об успешном обнаружении теплогенератора
					$heater_status_html = "<br><strong>поддерживаемый теплогенератор</strong>";
					
					# выставляем флаг необходимости создать выпадающий список семейств теплогенераторов
					$create_heater_series_selecton = 1;
				  }
				  
			  }

			if ($regulator_cgifilename ne "") # регулятор выбран 
			  {
				# подключаем общие функции регулятора
				my $common_subs_fname = $regulator_cgifilename."_common_subs";
				eval `$getcode_executable \./regulator/$common_subs_fname $checks_passed 2>/dev/null`; 
				if ($@) {warn $@;} # если ошибка то пишем в лог

				# подключаем основной исполняемый файл для найденного регулятора
				# в нем формируется вывод html опций для данного регулятора в переменную $regulator_options_html
				eval {require $regulator_cgi_dir.$regulator_cgifilename.".cgi";};
				if ($@) {warn $@;} # если ошибка то пишем в лог
					
				# если необходимости создать выпадающий список семейств теплогенераторов
				if ($create_heater_series_selecton)
				  {
					# читаем код семейства (если уже установлен)
					my $saved_series_code = &read_regulator_option("heaterseriescode");

					# формируем список доступных семейств котлов
					local $heater_series_options = "";

					# подключаем хэш с базой данных по артикулам
					eval {require "./db/main_devices_database.cgi";};

					foreach my $series_code (keys %series_name) 
					  {
						my $selected = "";
						my $selected_sign = "";
						if ($series_code eq $saved_series_code)
						  {
							$selected = " selected";
							$selected_sign = " - выбрано";
						  }
						$heater_series_options = $heater_series_options."\n<option value=".'"'.$series_code.'"'.$selected.'>'.$series_name{$series_code}.$selected_sign.'</option>';
					  }

					# выводим html для выбора семейства теплогенераторов
					$heater_series_selection_html = join("",&ssi_include($page_templates_dir."heater_series_selection.html"));
				  }
				
				# для каждого регулятора должен быть свой HTML шаблон в папке html шаблонов страниц с именем [regulator_cgifilename]_options.html
				$regulator_options_html = join("",&ssi_include($page_templates_dir.$regulator_cgifilename."_config_options.html"));

				# добавляем ссылку на настройку каскада
				$cascade_setup_link = "<p><a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=cascadesettings&rnd=$rnd' $link_pageloader_js>настройка каскада теплогенераторов</a></p>";

				# добавляем предупреждение при удалении регулятора
				my $java_script_text="ПОДТВЕРДИТЕ УДАЛЕНИЕ КОНФИГУРАЦИИ ОБОРУДОВАНИЯ\\n\\nПри удалении конфигурации оборудования все настройки сделанные в разделе [Конфигурация параметров системы] будут  удалены.\\n\\nТакже будут удалены все настройки страницы [Параметры], настройки отправки параметров на сервис Narodmon и настройки управления системой при помощи внешнего контакта.\\n\\nНастройки в самом регуляторе НЕ БУДУТ ЗАТРОНУТЫ.";
				$conf_js = 'onSubmit="'."if(confirm('".$java_script_text."')){return true;}else{return false;}".'"';  

				$button_text = "удалить конфигурацию оборудования";
				$extraclass = " button-outline";
				$regulator_status_html = "<p class ='oktext'>$regulator_name$heater_status_html</p>";
				$regulator_subaction = "deleteregulator";
				$scan_hint = "";
			  }
			
			# выводим страницу адаптации системы под оборудование
			$action_output = join("",&ssi_include($page_templates_dir."settings_ebussetregulator.html"));
		  }
		else # либо адаптер не подключен / шина не подключена
		  {
			$action_output = join("",&ssi_include($page_templates_dir."adapter_or_ebus_error.html")); 
		  }
	  }
   else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
elsif ($this_todo eq "cascadesettings") ###### настройка каскада ######
  {
    # проверяем права пользователя
    if ($permissions_level == 2)
      {
		# проверяем подключен ли адаптер и есть ли сигнал в шине
		my ($adapter_present, $ebus_connected) = &check_ebus_adapter_present_connected_to_ebus;

		if ($adapter_present eq "yes" and $ebus_connected eq "yes")
		  {
			# доступ к настройке только если регулятор опознан
			my $regulator_circuitname = &read_regulator_option("circuitname");

			if ($regulator_circuitname ne "") # регулятор выбран 
			  {
				# инициализируем html с информацией и настройками каскада
				local $cascade_html = "";

				# проверяем включена ли поддержка каскада в параметрах запуска ebusd
				
				# инициализируем и читаем опции запуска EBUSD
				my $ebusdopts=&read_ebusd_runoptions_config;
				
				# если поддержка каскада включена
				if ($ebusdopts =~/--latency=100000/)
				  {
					# действие - сохранение настроек 
					if ($this_subaction eq "savesettings")
					  {
						# в цикле просматриваем все поля формы
						for (my $this_addr = 2; $this_addr <= 8; $this_addr+=1)
						  {
							my $this_heat_generator_family = $query->param("cascade_heater_".$this_addr);
							
							# если значение семейства для текущего пустое то удаляем параметр
							if ($this_heat_generator_family ne "")
							  {
								# обновляем или сохраняем семейство теплогенератора								
								$dbh->do("INSERT OR REPLACE INTO regulator (optname, optvalue) VALUES (?, ?)", undef, "cascade_heater_".$this_addr, $this_heat_generator_family);

							  }
							else 
							  {
								# удаляем теплогенератор								
								$dbh->do("DELETE FROM regulator WHERE optname = ?", undef, "cascade_heater_".$this_addr);

							  }
						  }					
					  }
				
					### показ HTML ###

					# выводим состояние и настройки каскада
					$cascade_html = &generate_cascade_html;

					if ($cascade_html eq "")
					  {
						$cascade_html = "<p><strong>не найдены модули VR32</strong><br><small>если Вы уверены в наличии каскадного подключения, попробуйте запустить сканирование устройств подключеных к E-BUS шине в разделе <a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=ebusdiag&rnd=$rnd'><strong>диагностика&nbsp;работы</strong></a></small></p><hr style='margin-bottom: 1.6rem; margin-top:1.6rem'>";
					  }
					elsif ($eval_limitation == 0) # выводим заголовок формы и кнопку сохранения параметров
					  {
						$cascade_html = "<form method='post' action='/cgi-bin/webcontrol.cgi?rnd=$rnd#result'><input type='hidden' name='exec' value='settings'><input type='hidden' name='subaction' value='savesettings'><input type='hidden' name='todo' value='cascadesettings'>".$cascade_html."<p style='margin-bottom: 0.8rem; padding-top: 0.8rem;'><input class='button' type='submit' value='сохранить'> <a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=cascadesettings&rnd=$rnd' class='float-right' $link_pageloader_js>обновить страницу</a></p><p class='errtext'><small><img src='/i/infoor.svg' style='vertical-align:middle' width='14' height='14'> внимательно прочтите информацию о выборе семейства теплогенератора, размещенную выше</small></p></form>";
					  }
					else # находимся в ознакомительном режиме
					  {
						$cascade_html = $cascade_html."<p class='errtext'><small><img src='/i/error.svg' width='12' height='12'>&nbsp;&nbsp;<strong>ОГРАНИЧЕНИЕ ОЗНАКОМИТЕЛЬНОЙ ВЕРСИИ</strong><br>В ознакомительной версии настройка каскада невозможна.</small></p>";
					  }
				  }
				else # не включена поддержка каскада в настройках ebusd
				  {
					$cascade_html = "<p class='errtext'><img src='/i/error.svg' height='12' width='12'><small>&nbsp;&nbsp;<strong>Выключена поддержка каскадного подключения!</strong><br><a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=ebusdconfigedit&rnd=$rnd'>включите поддержку каскадного подключения</a></small></p><hr style='margin-bottom: 1.6rem; margin-top:1.6rem'>";
				  }
				
				# показываем страницу управления параметрами
				$action_output = join("",&ssi_include($page_templates_dir."settings_cascade.html"));
			  }
			else # регулятор не выбран
			  {
				# выводим сообщение о том что регулятор не выбран
				$action_output = join("",&ssi_include($page_templates_dir."regulator_not_set.html"));
			  }
		  }
		else # либо адаптер не подключен / шина не подключена
		  {
			$action_output = join("",&ssi_include($page_templates_dir."adapter_or_ebus_error.html")); 
		  }
	  }
    else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
elsif ($this_todo eq "userparamscfg") ###### управление списком пользовательских параметров на странице [параметры] ######
  {
    # проверяем права пользователя
    if ($permissions_level == 2)
      {
		# проверяем подключен ли адаптер и есть ли сигнал в шине
		my ($adapter_present, $ebus_connected) = &check_ebus_adapter_present_connected_to_ebus;

		if ($adapter_present eq "yes" and $ebus_connected eq "yes")
		  {
			# доступ к настройке только если регулятор опознан
			my $regulator_circuitname = &read_regulator_option("circuitname");

			if ($regulator_circuitname ne "") # регулятор выбран 
			  {
				# добавление пользовательского параметра в таблицу userparams ###
				if ($this_subaction eq "addparam" and $query->param('paramtoadd') ne "")
				  {
					# получаем имя устройства и значение параметра
					my ($circuitname,$paramname) = split (/;/, scalar $query->param('paramtoadd'));

					# проверяем допустимый формат имени контура и параметра (латиница, цифры, точка, дефис, подчеркивание)
					if ($circuitname =~ /^[a-zA-Z0-9._-]+$/ and $paramname =~ /^[a-zA-Z0-9._-]+$/)
					  {
						# добавляем параметр в БД (если нет с таким именем и устройством и не превышен лимит)
						$dbh->do("INSERT INTO userparams (position, paramname, circuitname) SELECT (SELECT COUNT(paramid) FROM userparams) + 1, ?, ? WHERE NOT EXISTS(SELECT 1 FROM userparams WHERE LOWER(paramname) = LOWER(?) AND LOWER(circuitname) = LOWER(?)) AND (SELECT COUNT(paramid) FROM userparams) < CAST(? AS INTEGER)", undef, $paramname, $circuitname, $paramname, $circuitname, $max_user_params);
					  }
				  }

				# установка и отмена установки страницы "параметры" по умолчанию
				if ($this_subaction eq "setasdefault")
				  {
					# изменение настроек уведомления
					if ($query->param('params_is_default_page') eq "yes")
					  {
						# добавляем или обновляем состояния опции
						$dbh->do("INSERT OR REPLACE INTO notifications (optname,optvalue) VALUES ('default_execute','params')");
					  }  
					else
					  {
						# удаляем строку из таблицы опций
						$dbh->do("DELETE FROM notifications WHERE optname = 'default_execute'");
					  }
				  }

				# удаление параметра из таблицы
				if ($query->url_param('deleteparam') =~/^[0-9]+$/)
				  {					
					# получаем позицию удаляемого параметра
					my $delete_param_position = &get_userparam_position(scalar $query->url_param('deleteparam'));
					
					# если позиция не пуста т.е. параметр существует 
					if ($delete_param_position ne "")
					  {
						# удалем позицию со сдвигом номеров позиций через транзакцию						
						eval{
							$dbh->begin_work;
							
							# сначала удаляем параметр
							$dbh->do("DELETE FROM userparams WHERE paramid = ?", undef, scalar $query->url_param('deleteparam')) or die $dbh->errstr;
							
							# уменьшаем все позиции на одну после позиции удаленного параметра
							$dbh->do("UPDATE userparams SET position = position - 1 WHERE position > ?", undef, $delete_param_position) or die $dbh->errstr;
							
							$dbh->commit;
							};

						# откат при ошибке
						if ($@)
						  {
							eval {$dbh->rollback;};
						  }						
					  }
				  }


				# если происходит обновление значений параметра 
				if ($this_subaction eq "updateparam" and $query->param('editparam') =~/^[0-9]+$/)
				  {	
					# получаем позицию обновляемого параметра
					my $update_param_position = &get_userparam_position(scalar $query->param('editparam'));
					
					# если позиция не пуста т.е. параметр существует 
					if ($update_param_position ne "")
					  {
						# проверяем формат названия параметра
						my $new_translation = &prepaire_SAFE_text(scalar $query->param('translation'),"nohtmlsigns");
						
						# убираем из комментария символ $
						$new_translation =~ s/\$//g;
						
						if ($new_translation ne "")
						  {
							# ограничиваем длину названия
							$new_translation = substr($new_translation,0,$max_user_param_name_length);
							
							# разрываем слишком длинные строки
							$Text::Wrap::columns = 40;
							$Text::Wrap::separator2 =" ";
							$Text::Wrap::break = '\s';

							$new_translation = wrap('', '', $new_translation);
							
							# перекодируем из кодировки 1251 в кодировку (UTF-8)  
							$new_translation = decode('Windows-1251', $new_translation);
							
							# обновляем название параметра							
							$dbh->do("UPDATE userparams SET translation = ? WHERE paramid = ?", undef, $new_translation, scalar $query->param('editparam'));							
						  }

						# изменение позиции параметра вверх 
						if ($query->param('paramposition') eq "moveup" and $update_param_position > 1 )
						  {
							my $edit_param_id = scalar $query->param('editparam');

							# атомарно меняем позиции текущего и верхнего параметров местами
							$dbh->do("UPDATE userparams SET position = CASE WHEN paramid = ? THEN position - 1 ELSE position + 1 END WHERE position IN (?, ?) AND EXISTS (SELECT 1 FROM userparams WHERE paramid = ? AND position = ? AND position > 1)", undef, $edit_param_id, $update_param_position, ($update_param_position - 1), $edit_param_id, $update_param_position);
						  }

						# изменение позиции параметра вниз
						if ($query->param('paramposition') eq "movedown" and $update_param_position < (&get_number_of_userparams) )
						  {
							my $edit_param_id = scalar $query->param('editparam');

							# атомарно меняем позиции текущего и нижнего параметров местами
							$dbh->do("UPDATE userparams SET position = CASE WHEN paramid = ? THEN position + 1 ELSE position - 1 END WHERE position IN (?, ?) AND EXISTS (SELECT 1 FROM userparams WHERE paramid = ? AND position = ? AND position < (SELECT COUNT(paramid) FROM userparams))", undef, $edit_param_id, $update_param_position, ($update_param_position + 1), $edit_param_id, $update_param_position);
						  }
					  }
				  }

				### показ HTML ###

				# получаем id редактируемого параметра и проверяем есть ли такой параметр в таблице (если есть то выводим html редактирования, если нет - то список параметров)
				my $edit_parameter_id = $query->url_param('editparam'); #get
				
				if ($edit_parameter_id eq "")
				  {
					$edit_parameter_id = $query->param('editparam'); # post
				  }

				# читаем кол-во параметров в таблице = числу строк
				local $show_usrparamscnt = &get_number_of_userparams;

				# читаем circuitname теплогенератора
				my $heater_circuitname = &read_regulator_option("heatercircuitname");

				# читаем базу переводов специфическую для данного регулятора - используется в функции [generate_circuit_available_params_list_html]
				eval {require "./db/".$regulator_circuitname."_default_ebusd_paramnames_db.cgi";};

				# проверяем есть ли такой параметр
				if (&check_userparam_present($edit_parameter_id) eq "1")	
				  {
					# формируем html c данными о редактируемом параметре
					$action_output = &edit_userparam($regulator_circuitname, $heater_circuitname, $edit_parameter_id);
				  }
				else # нет такого id или мы не редактируем параметр
				  {
					# галочка "страница по умолчанию" снята
					local $default_page_checked = "";
					
					# если страница по умолчанию =  "параметры" (params) то устанавливаем галку
					if ((&get_default_execute) eq "params")
					  {
						$default_page_checked = " checked";
					  }

					# генерируем список параметров регулятора
					local $params_options_html = &generate_circuit_available_params_list_html($regulator_circuitname,"[Р] ");
					
					if ($heater_circuitname ne "") # также есть теплогенератор 
					  {
						# добавляем список параметров для теплогенератора
						$params_options_html = $params_options_html.&generate_circuit_available_params_list_html($heater_circuitname,"[Т] ");
					  }
					
					# по умолчанию кнопка добавления параметра активна
					local $add_button_disabled = "";
					
					# если достигли максимального колчиества параметров то выключаем кнопку добавления
					if (($show_usrparamscnt*1) >= $max_user_params)
					  {
						$add_button_disabled = " disabled";
					  }
					
					# формируем строки пользовательских параметров
					local $user_params_html = &generate_userparams_list($regulator_circuitname, $heater_circuitname);

					if ($eval_limitation == 1)
					  {
						$user_params_html = '<p class="errtext"><small><img src="/i/error.svg" height="12" width="12">&nbsp;&nbsp;<strong>ОГРАНИЧЕНИЕ ОЗНАКОМИТЕЛЬНОЙ ВЕРСИИ</strong><br>Независимо от количества параметров, настроенных ниже, на странице "параметры" будет показан только параметр находящийся в позиции под номером 1 (самый верхний).</small></p>'.$user_params_html;
					  }
					
					
					# показываем страницу управления параметрами
					$action_output = join("",&ssi_include($page_templates_dir."settings_userparams_cfg.html"));
				  }
			  }
			else # регулятор не выбран
			  {
				# выводим сообщение о том что регулятор не выбран
				$action_output = join("",&ssi_include($page_templates_dir."regulator_not_set.html"));
			  }
		  }
		else # либо адаптер не подключен / шина не подключена
		  {
			$action_output = join("",&ssi_include($page_templates_dir."adapter_or_ebus_error.html")); 
		  }
	  }
    else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
elsif ($this_todo eq "notifications") ###### настройка Telegram - уведомлений ######
  {
   # проверяем права пользователя
    if ($permissions_level == 2)
      {
		# инициализируем html
		local $notifications_on_off_html = "";
		local $notifications_controls = "";
		local $diagnostic_message = "";
		local $bot_token_value = "";
		
		# снача производим необходимые действия
		# сначала проверяем включено ли уведомление через Telegram -  читаем состоянии опции в таблице notifications
		my $notifications_enabled = &read_notifications_option("notifications_enabled");

		if ($notifications_enabled eq "yes")
		  {
			# обработка действий - выключение уведомлений
			if ($this_subaction eq "disable_notifications")
			  {
				# удаляем строку из таблицы опций
				$dbh->do("DELETE FROM notifications WHERE optname = 'notifications_enabled'");
			  }
			
			# добавление токена и изменение опции уведомлений телеграм пользователей при изменении настроек системы через телеграм
			if ($this_subaction eq "savetoken")
			  {
				my $bot_token = $query->param('bot_token');

				# убираем пробелы 
				$bot_token =~ s/ +//g;

				# проверяем формат токена
				if ($bot_token =~/[^\-_a-zA-Z0-9:]+/) # Only characters A-Z, a-z, 0-9, _ and - are allowed
				  {
					$diagnostic_message ="<p class='errtext'>неверный формат токена</p>";
				  }
				elsif ($bot_token ne "")
				  {
					# добавляем или обновляем информацию о токене					
					$dbh->do("INSERT OR REPLACE INTO notifications (optname, optvalue) VALUES ('bot_token', ?)", undef, $bot_token);

				  }

			  
				# изменение настроек уведомления
				if ($query->param('notify_other_tlg_users') eq "yes")
				  {
					# добавляем или обновляем состояния опции
					$dbh->do("INSERT OR REPLACE INTO notifications (optname,optvalue) VALUES ('notify_other_tlg_users','yes')");
				  }  
				else
				  {
					# удаляем строку из таблицы опций
					$dbh->do("DELETE FROM notifications WHERE optname = 'notify_other_tlg_users'");
				  }
			  }
		  }
		else # уведомления выключены
		  {
			# обработка действий - включение уведомлений
			if ($this_subaction eq "enable_notifications")
			  {
				# добавляем строку в таблицу опций
				$dbh->do("INSERT INTO notifications (optname,optvalue) SELECT 'notifications_enabled','yes' WHERE NOT EXISTS(SELECT 1 FROM notifications WHERE optname = 'notifications_enabled')");
			  }
		  }		

		# если были действия то перечитываем состояние еще раз 
		if ($this_subaction eq "enable_notifications" or $this_subaction eq "disable_notifications")
		  {
			$notifications_enabled = &read_notifications_option("notifications_enabled");
		  }


		if ($notifications_enabled eq "yes")
		  {
			my $number_of_telegram_users = "";
			my $this_tlguserid = "";
			
			# если добавляем пользователя - читаем кол-во пользователей в таблице 
			if ($this_subaction eq "adduser")
			  {
				$number_of_telegram_users = &get_number_of_telegram_users;
			  }
			
			# если редактируем пользователя то читаем его id
			if ($this_subaction eq "edituser")
			  {
				if ($query->url_param('userid') ne "")
				  {
					$this_tlguserid = $query->url_param('userid');
				  }
				elsif ($query->param('userid') ne "")
				  {
					$this_tlguserid = $query->param('userid');	
				  }

				# тут же делаем удаление пользователя
				if ($query->url_param('deleteuser') eq "1" and $this_tlguserid =~/^[0-9]+$/)
				  {
					# удаляем пользователя					
					$dbh->do("DELETE FROM telegramusers WHERE tlgid = ?", undef, $this_tlguserid);
				  }

			  }
			
			# если добавляем пользователя
			if ($this_subaction eq "adduser" and $number_of_telegram_users ne "" and ($number_of_telegram_users*1) < $max_telegram_users)
			  {
				# пробуем подключится к серверу Telegram
				
				# читаем значение токена
				$bot_token_value = &read_notifications_option("bot_token");
				
				# инициализируем переменные 
				my $result = "";
				my $bot_error = 0;
				
				# подключаем нужный модуль
				use WWW::Telegram::BotAPI;
				my $api = WWW::Telegram::BotAPI->new (token => $bot_token_value); 

				# задаем таймаут на операцию в секундах
				$api->agent->timeout($telegram_timeout_sec);
				
				# пытаемся получить имя нашего бота (если ошибка то выводим)
				$result = eval { $api->getMe->{result}{username} } or  $bot_error = 1;

				# если ошибка подключения
				if ($bot_error == 1)
				  {
					$diagnostic_message ="<p class='errtext'>ошибка подключения бота:<br><strong>".encode('Windows-1251', $api->parse_error->{msg})."</strong></p>";
					$diagnostic_message = $diagnostic_message."<p><a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=notifications&rnd=$rnd'>вернуться к настройкам уведомления</a></p>";
				  }
							
				if ($result ne "" and $bot_error == 0)
				  {
					# перекодируем из кодировки (UTF-8) в кодировку 1251   
					$result = encode('Windows-1251', $result);
					
					# убираем символы которые могут повредить вывод HTML
					$result =~ s/</&lt;/g;
					$result =~ s/>/&gt;/g;
					
					# выводим имя бота
					$diagnostic_message = "<p class='oktext'>Telegram бот подключен<br><a href='https://t.me/".$result."' target='_blank'><strong>\@".$result."</strong></a></p>";
					
					# если authtext не пусто, значит ищем пользователя 
					$auth_text = $query->param('authtext');
					
					my $user_found = 0;
					
					if ($auth_text ne "")
					  {
						# убираем символы повреждающие html
						$auth_text =~ s/<//g;
						$auth_text =~ s/>//g;

						# сколько сообщений "назад" просматриваем в поисках текста пользователя (x100)
						my $iterations = 5;
					
						
						my $user_tlgid = "";
						my $user_tlgname = "";
						
						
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
									$diagnostic_message = $diagnostic_message."<p class='errtext'>ошибка получения сообщений:<br><strong>".encode('Windows-1251', $api->parse_error->{msg})."</strong></p>";
								  
									# сразу выходим из цикла
									last;
								  }	
								else
								  {
									# получаем количество событий в группе из 100 прочитанных событий
									my $events_cnt = @{$updates->{"result"}}; 
									
									# далее в пределах группы ищем пользователя
									for my $u (@{$updates->{"result"}}) 
									  {     
										# получаем текст сообщения отправленного боту
										my $text = lc (encode('Windows-1251', $u->{"message"}{"text"}));
										
										# убираем пробелы
										$text =~ s/ +//g;
										
										# убираем символы конца строки
										$text =~ s/\r+//g;
										$text =~ s/\n+//g;
										
										# сравниваем полученный текст с заданным
										if ($text eq lc($auth_text))
										  {
											my $chatid = $u->{"message"}{"chat"}{"id"};
											my $username = $u->{"message"}{"chat"}{"username"};
											my $firstname = $u->{"message"}{"chat"}{"first_name"};
											
											# если нет имени пользователя пытаемся использовать просто имя
											if ($username eq "" and $firstname ne "")
											  {
												$username = $firstname;
											  }
											
											# проверяем есть ли пользователь с таким Telegram id
											if (&check_telegram_user_present($chatid) eq "1") 
											  {
												$diagnostic_message = "<p class='oktext'>пользователь <strong>уже добавлен</strong></p>";
											  }
											else
											  {
												# добавление в БД (т.к. Telegram использует кодировку UTF-8 то пишем значение в базу без перекодирования)
												
												# флаг ошибки SQL
												my $sql_error = 0;
												
												# собственно добавление пользователя в БД (если есть с таким tlgid, то не добавляем)												
												my $rows_affected = $dbh->do("INSERT INTO telegramusers (tlgid, tlgnickname, notifyuser) SELECT ?, ?, 1 WHERE NOT EXISTS(SELECT 1 FROM telegramusers WHERE tlgid = ?) AND (SELECT COUNT(tlgid) FROM telegramusers) < CAST(? AS INTEGER)", undef, $chatid, $username, $chatid, $max_telegram_users) or $sql_error = 1;

												if ($sql_error == 0 and $rows_affected > 0)
												  {
													# отправляем сообщение в чат пользователю об успешном добавлении
													my $user_added_msg = decode('Windows-1251', "Пользователь успешно добавлен.");
													eval {$api->sendMessage({chat_id => $chatid, text => $user_added_msg})->{ok} };
													
													# разный вывод в зависимости от того есть имя пользователя или нет
													if ($username ne "")
													  {
														my $safe_username = &do_not_allow_html_output(encode('Windows-1251', $username));
														$safe_username =~ s/\$//g;
																												
														$diagnostic_message = "<p class='oktext'>успешно добавлен пользователь<br><strong>\@".$safe_username."</strong> (".encode('Windows-1251', $chatid).")</p>";
													  }
													else
													  {
														$diagnostic_message = "<p class='oktext'>успешно добавлен пользователь<br><strong>\@".encode('Windows-1251', $chatid)."</strong></p>";
													  }
												  }
												elsif ($sql_error == 0 and $rows_affected == 0)
												  {
													$diagnostic_message = "<p class='errtext'><strong>не удалось добавить пользователя (превышен лимит или пользователь уже существует)</strong></p>";
												  }												
												else
												  {
													$diagnostic_message = "<p class='errtext'><strong>ошибка БД при добавлении пользователя</strong></p>";
												  }
											  }
											# пользователь найден
											$user_found = 1;
											
											# выходим из внутреннего цикла
											last;
											
										  }
									  }

									# как только количество событый становится меньше 100 значит это последняя группа и больше групп по 100 сообщений нет - выходим
									# или пользователь найден

									if ($events_cnt < 100 or $user_found == 1)
									  {
										last;
									  }
								  }				
								
								# переходим к следующей итерации (группе из 100 сообщений)
								$iterations -= 1;
							}
					  }
					else # authtext пустой 
					  {
						# выводим случайно сгенерированный текст для отправки боту
						$auth_text= uc(&generate_rnd_string(8));
												  
						# если нет ошибок подключения к серверу telegram
						if ($bot_error == 0)
						  {
							# сбрасываем историю предыдущих сообщений отправленных боту (offset =-1 оставляет только последнее сообщение)
							eval { $api->getUpdates({timeout => 5, offset => -1, allowed_updates => ['message']}); } or $bot_error = 1;

							if ($bot_error == 1)
							  {
								$diagnostic_message = $diagnostic_message."<p class='errtext'>ошибка очистки истории сообщений:<br><strong>".encode('Windows-1251', $api->parse_error->{msg})."</strong></p>";
							  }	
						  } 
					  
					  }
					
					# если пользователь не найден то показываем кнопку поиска
					if ($user_found == 1)
					  {
						$show_auth_text_add_controls = "<p><a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=notifications&rnd=$rnd#userlist' class='button'>вернуться к странице настроек telegram</a></p>";
					  }
					else
					  {
						$show_auth_text_add_controls = "<p><strong>Отправьте приведенный ниже текст боту (регистр не имеет значения) и только затем нажимайте кнопку ".'"'."поиск пользователя".'"'.".</strong></p><h4><strong>$auth_text</strong></h4><p><input type='hidden' name='subaction' value='enable_notifications'><p><input class='button' type='submit' value='поиск пользователя'></p><p><a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=notifications&rnd=$rnd#userlist'>вернуться к странице настроек Telegram</a></p>";
					  }
				  }

				# выводим управляющие элементы добавления пользователя
				$action_output = join("",&ssi_include($page_templates_dir."settings_notifications_adduser.html"));
			  }
			elsif ($this_subaction eq "edituser" and &check_telegram_user_present($this_tlguserid) eq "1") # если редактируем пользователя
			  {
				# выполняем действия				
				
				# отправка тестового уведомления
				if ($query->param('sendtestnotification') eq "yes")
				  {
					# пробуем подключится к серверу Telegram
					
					# читаем значение токена
					my $bot_token_value = &read_notifications_option("bot_token");
					
					# инициализируем переменные 
					my $result = "";
					my $bot_error = 0;
					
					# подключаем нужный модуль
					use WWW::Telegram::BotAPI;
					my $api = WWW::Telegram::BotAPI->new (token => $bot_token_value); 

					# задаем таймаут на операцию в секундах
					$api->agent->timeout($telegram_timeout_sec);
					
					# пытаемся получить имя нашего бота (если ошибка то выводим)
					$result = eval { $api->getMe->{result}{username} } or  $bot_error = 1;

					# если ошибка подключения
					if ($bot_error == 1 or $result eq "")
					  {
						$diagnostic_message ="<p class='errtext'>ошибка подключения бота:<br><strong>".encode('Windows-1251', $api->parse_error->{msg})."</strong></p>";
					  }
					else # переходим к отправке
					  {
						my $sendmsg_result = 0;
						
						my $test_msg = decode('Windows-1251', "Это тестовое сообщение от программы Webcontrol.");
						$sendmsg_result =  eval { $api->sendMessage({chat_id => $this_tlguserid, text => $test_msg})->{ok} } or $bot_error = 1;
						
						if ($bot_error == 1 or $sendmsg_result == 0)
						  {
							$diagnostic_message ="<p class='errtext'>ошибка при отправке тестового сообщения:<br><strong>".encode('Windows-1251', $api->parse_error->{msg})."</strong></p>";
						  }
						else
						  {
							$diagnostic_message ="<p class='oktext'>тестовое сообщение <strong>успешно отправлено</strong></p>";
						  }
					  }
				  }
							
				# обновление опции отправки уведомлений
				if ($query->param('setusernotifications') =~ /^(0|1)$/)
				  {
					# собственно обновляем в таблице					
					$dbh->do("UPDATE telegramusers SET notifyuser = ? WHERE tlgid = ?", undef, scalar $query->param('setusernotifications'), $this_tlguserid);
				  }
				
				
				# обновление опции управления через телеграм
				if ($query->param('setusercancontrol') =~ /^(0|1)$/)
				  {
					# собственно обновляем в таблице					
					$dbh->do("UPDATE telegramusers SET usercancontrol = ? WHERE tlgid = ?", undef, scalar $query->param('setusercancontrol'), $this_tlguserid);
				  }
				
				# отображение
				local $show_tlguser = "";
				local $notification_html = "";
				local $usercancontrol_html = "";
				local $show_tlguserid = $this_tlguserid;
				
				# получаем данные о пользователе
				my $this_sql_error = 0;

				my $sth = $dbh->prepare("SELECT tlgnickname, notifyuser, usercancontrol FROM telegramusers WHERE tlgid = ?1") or $this_sql_error=1;
				$sth->execute($this_tlguserid) or $this_sql_error=1;

				if ($this_sql_error == 0)
				  {
					my @row = $sth->fetchrow_array();
					my $tlgusername = $row[0];
					my $tlgusernotification = $row[1];
					my $tlgusercancontrol = $row[2];
					
					$sth->finish();

					# перекодируем из кодировки (UTF-8) в кодировку 1251   
					$tlgusername = encode('Windows-1251', $tlgusername);
				  
					$tlgusername = &do_not_allow_html_output($tlgusername);
					$tlgusername =~ s/\$//g;
				  
					if ($tlgusername ne "")
					  {
						$show_tlguser = "<strong>\@".$tlgusername."</strong> (".$this_tlguserid.")";
					  }			  
					else
					  {
						$show_tlguser = "<strong>\@".$this_tlguserid."</strong>";
					  }
				  
					if ($tlgusernotification eq "1")
					  {
						$notification_html = "<input type='hidden' name='setusernotifications' value='0'>";
						$notification_html = $notification_html."<p class ='oktext'><strong>отправка уведомлений включена</strong></p><p><small><img src='/i/info.svg' style='vertical-align:middle' height='14' width='14'> при возникновении ошибок, или если другие телеграм-пользователи изменили настройки системы, пользователь будет получать от Telegram-бота соответствующие уведомления.</small></p><p><input class='button button-outline' type='submit' value='выключить уведомления'></p>";
					  }
					else
					  {
						$notification_html = "<input type='hidden' name='setusernotifications' value='1'>";
						$notification_html = $notification_html."<p><strong>отправка уведомлений выключена</strong></p><p><small><img src='/i/info.svg' style='vertical-align:middle' height='14' width='14'> пользователь не будет получать от Telegram-бота никаких уведомлений.</small></p><p><input class='button' type='submit' value='включить уведомления'></p>";
					  }
				  
				  
				    if ($tlgusercancontrol eq "1")
					  {
						$usercancontrol_html = "<input type='hidden' name='setusercancontrol' value='0'>";
						$usercancontrol_html = $usercancontrol_html."<p class ='oktext'><strong>управление системой разрешено</strong></p><p><small><img src='/i/info.svg' style='vertical-align:middle' height='14' width='14'> пользователь может управлять системой через отправку <a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=notifications&subaction=tlgbotcmdreference'>команд</a> телеграм боту.</small></p><p><input class='button button-outline' type='submit' value='запретить управление'></p>";
					  }
					else
					  {
						$usercancontrol_html = "<input type='hidden' name='setusercancontrol' value='1'>";
						$usercancontrol_html = $usercancontrol_html."<p><strong>управление системой запрещено</strong></p><p><small><img src='/i/info.svg' style='vertical-align:middle' height='14' width='14'> пользователю запрещено управлять системой через отправку <a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=notifications&subaction=tlgbotcmdreference'>команд</a> телеграм боту.</small></p><p><input class='button' type='submit' value='разрешить управление'></p>";
					  }
				  
				  }
				
				# выводим html редактирования пользователя
				$action_output = join("",&ssi_include($page_templates_dir."settings_notifications_edituser.html"));
			  }
			elsif ($this_subaction eq "tlgbotcmdreference") # если надо вывести справку по командам бота для текущего регулятора
			  {
				# инициализируем переменную содержащую html справки по всем командам бота
				local $bot_commands_reference = "";
				
				# получаем cgi имя файлов регулятора
				$regulator_cgi_filename = &read_regulator_option("cgifilename");
				
				# если регулятор выбран, то подключаем описание специфичных команд бота для текущего регулятора
				if ($regulator_cgi_filename ne "") 
				  {
					# подключаем общие функции регулятора
					my $common_subs_fname = $regulator_cgi_filename."_common_subs";
					eval `$getcode_executable \./regulator/$common_subs_fname $checks_passed 2>/dev/null`; 
					if ($@) {warn $@;} # если ошибка то пишем в лог
				  }					

				# далее выводим справку по командам из хэша
				foreach my $botcmd_pos (sort { $a <=> $b } keys %bot_commands_help_cmdname)
						{
						  # читаем справочный текст по командам из соответствующих хэшей
						  my $bot_cmd_name = $bot_commands_help_cmdname{$botcmd_pos};
						  my $bot_cmd_desc = $bot_commands_help_cmddesc{$botcmd_pos};
						  
						  # преобразуем \n \x{0a} в <br>
						  $bot_cmd_name =~s /\n/<br>/g;
						  $bot_cmd_desc =~s /\n/<br>/g;
						  
						  # добавляем справку по команде
						  $bot_commands_reference = $bot_commands_reference."<p><small><strong>$bot_cmd_name</strong><br>$bot_cmd_desc</small></p>";
						}
				
				# выводим html справки по командам бота
				$action_output = join("",&ssi_include($page_templates_dir."settings_notifications_botcmd.html"));
			  }
			else # если не редактирование и не добавление пользователя и не справка по командам бота то показываем начальную страницу управления уведомлениями
			  {
				# кнопка добавления пользователей включена
				$disable_adduser= "";

				# переменная флаг включения опции уведомления
				$notify_other_tlg_users_enabled = "";

				# читаем значение опции уведомлений
				if (&read_notifications_option("notify_other_tlg_users") eq "yes")
				  {
					$notify_other_tlg_users_enabled = " checked";
				  }

				# читаем значение токена
				$bot_token_value = &read_notifications_option("bot_token");

                # если токен бота отсутствует то не подключаемся
				if ($bot_token_value eq "" )
				  {
					$disable_adduser=" disabled";
				  }
				else # токен присутствует
				  {
					# пробуем подключится к серверу Telegram
					my $result = "";
					my $bot_error = 0;
					
					# подключаем нужный модуль
					use WWW::Telegram::BotAPI;
					my $api = WWW::Telegram::BotAPI->new (token => $bot_token_value); 

					# задаем таймаут на операцию в секундах
					$api->agent->timeout($telegram_timeout_sec);
					
					# пытаемся получить имя нашего бота (если ошибка то выводим)
					$result = eval { $api->getMe->{result}{username} } or  $bot_error = 1;

					# если ошибка подключения
					if ($bot_error == 1)
					  {
						$diagnostic_message ="<p class='errtext'>ошибка подключения бота:<br><strong>".encode('Windows-1251', $api->parse_error->{msg})."</strong></p>";
						$disable_adduser=" disabled";
					  }
					
					if ($result ne "")
					  {
						# перекодируем из кодировки (UTF-8) в кодировку 1251   
						$result = encode('Windows-1251', $result);
						
						# убираем символы которые могут повредить вывод HTML
						$result =~ s/</&lt;/g;
						$result =~ s/>/&gt;/g;
									
						# выводим имя бота
						$diagnostic_message = "<p class='oktext'>Telegram бот подключен<br><a href='https://t.me/".$result."' target='_blank'><strong>\@".$result."</strong></a></p>";
					  }
				  }

				# выводим кнопку выключения
				$notifications_on_off_html = "<input type='hidden' name='subaction' value='disable_notifications'><p><input class='button button-outline' type='submit' value='отключить взаимодействие через Telegram'></p>";
							
				# значение счетчика пользователей по умолчанию
				$telegram_users_cnt = 0;
				
				# выводим список телеграм пользователей (внутри ф-ции выставляется $telegram_users_cnt)
				$telegram_users_strings = &generate_telegram_users_list;
				
				# если кол-во пользователей достигло максимума то выключаем кнопку
				if ($telegram_users_cnt >= $max_telegram_users)
				  {
					$disable_adduser=" disabled";
				  }
				
				# инициализируем предупреждение NTFY
				local $ntfy_warning = "";
				
				# выводим предупрежедние о невыполнении команд если включено взаимодействие и выполнение команд NTFY
				if (&read_notifications_option("ntfy_execute_commands") eq "yes" and &read_notifications_option("ntfy_interaction_enabled") eq "yes")
				  {
					$ntfy_warning = "<p class='errtext'><small><img src='/i/infoor.svg' style='vertical-align:middle' height='14' width='14'>&nbsp;<strong>поскольку включена обработка управляющих команд через <a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=ntfy&rnd=$rnd'>NTFY-сервис</a>, обработка команд через Telegram-бота производится не будет</strong></small></p>";
				  }
				
				# получаем интервал запуска скрипта webcontrol через cron 
				local $webcontrol_cron_interval_in_minutes = &get_webcontrol_cron_time_period_minutes;
				
				# выводим управляющие элементы настройки уведомлений
				$notifications_controls = join("",&ssi_include($page_templates_dir."settings_notifications_controls.html"));
			  
				# выводим страницу настройки уведомлений
				$action_output = join("",&ssi_include($page_templates_dir."settings_notifications.html"));
			  }
		  }
		else
		  {	
			# выводим кнопку включения
			$notifications_on_off_html = "<p>взаимодействие через Telegram отключено</p><p><input type='hidden' name='subaction' value='enable_notifications'><p><input class='button' type='submit' value='включить'></p>";

			# выводим страницу настройки уведомлений
			$action_output = join("",&ssi_include($page_templates_dir."settings_notifications.html"));
		  }
	  }
    else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
elsif ($this_todo eq "vpnconfig") ###### управление VPN клиентом ######
  {
    # проверяем права пользователя
    if ($permissions_level == 2)
      {
		# инициализируем сообщение диагностики
		local $save_diagnostics = "";

		# пользовательская команда по умолчанию
		local $default_vpn_cmd ='ifname -- connection.autoconnect no ipv4.method auto ipv4.never-default true vpn.data "ipsec-enabled = yes, mru = 1400, mtu = 1400, password-flags = 0, refuse-chap = yes, refuse-mschap = yes, refuse-pap = yes, require-mppe = yes, persistent = true"';

		# действие - сохранение параметров (работет если нет разрешенного vpn соединения)
		if ($this_subaction eq "saveparams" and &read_vpn_option("vpn_enabled") eq "")		
		  {
			# инициализируем переменные и убираем опасные символы
			my $vpnserver = $query->param('vpnserver');
			my $vpnusername = $query->param('vpnusername');
			my $vpnpwd = $query->param('vpnpwd');
			my $vpnpsk = $query->param('vpnpsk');
			my $vpncmd = $query->param('vpncmd');

			my $usevpnki = $query->param('usevpncmd');
		
			# убираем пробелы
			$vpnserver =~ s/ +//g;
			$vpnusername =~ s/ +//g;
			$vpnpwd =~ s/ +//g;
			$vpnpsk =~ s/ +//g;	
			
			# заменяем несколько пробелов на 1
			$vpncmd =~ s/ +/ /g;	
			
			# убираем последний пробел
			$vpncmd =~ s/ $//g;

			# убираем первый пробел
			$vpncmd =~ s/^ //g;
			
			# убираем кавычки
			$vpnserver   =~ s/"+//g;
			$vpnusername =~ s/"+//g;
			$vpnpwd      =~ s/"+//g;
			$vpnpsk      =~ s/"+//g;	

			# убираем одинарную кавычку
			$vpncmd      =~ s/'+//g;	
			
			# убираем знаки <>
			$vpnserver   =~ s/<//g;
			$vpnusername =~ s/<//g;
			$vpnpwd      =~ s/<//g;
			$vpnpsk      =~ s/<//g;
			
			$vpncmd      =~ s/<//g;
			
			$vpnserver   =~ s/>//g;
			$vpnusername =~ s/>//g;
			$vpnpwd      =~ s/>//g;
			$vpnpsk      =~ s/>//g;
			
			$vpncmd      =~ s/>//g;

			# убираем $ из пользовательских параметров ВПН для обратной совместимости с настройками
			$vpncmd      =~ s/\$//g;

			# ограничиваем длину полей
			$vpnserver   = substr($vpnserver,0,200);
			$vpnusername = substr($vpnusername,0,200);
			$vpnpwd      = substr($vpnpwd,0,200);
			$vpnpsk      = substr($vpnpsk,0,200);					  
			$vpncmd      = substr($vpncmd,0,700);


			# флаг ошибки формата полей
			my $format_error = 0;

			# проверяем формат полей
			if ($vpnserver =~ /[^\-a-zA-Z0-9.]+/)
			  {
				$save_diagnostics =  "<p class='errtext'>недопустимые символы в имени сервера</p>";
			    $format_error = 1;
			  }

			if ($vpnusername =~ /[^\-a-zA-Z0-9.]+/)
			  {
				$save_diagnostics =  "<p class='errtext'>недопустимые символы в имени пользователя - используйте <strong>цифры, латинские буквы и . -</strong></p>";
			    $format_error = 1;
			  }
			
			if ($vpnpwd =~ /[^a-zA-Z0-9!@#%&*()_=+:;\$\^\-]+/)
			  {
				$save_diagnostics =  "<p class='errtext'>недопустимые символы в пароле пользователя - используйте <strong>цифры, латинские буквы и ! \@ # \$ % ^ & * ( ) - _ = + : ; </strong></p>";
			    $format_error = 1;
			  }

			if ($vpnpsk =~ /[^a-zA-Z0-9!@#%&*()_=+.\$\^\-]+/)
			  {
				$save_diagnostics =  "<p class='errtext'>недопустимые символы в предварительном ключе проверки подлинности - используйте <strong>цифры, латинские буквы и ! \@ # \$ % ^ & * ( ) - _ = + .</strong></p>";
			    $format_error = 1;
			  }

			if ($vpncmd =~ /[^ \/\-_a-zA-Z0-9:.,="+]+/)
			  {
				$save_diagnostics =  "<p class='errtext'>недопустимые символы в пользовательских параметрах VPN соединения - используйте <strong>цифры, пробел, латинские буквы и / - _ = : , ".'"'." . +</strong></p>";
			    $format_error = 1;
			  }

			# Проверяем, что все двойные кавычки парные (количество четное)
			if ((() = $vpncmd =~ /"/g) % 2 != 0)
			  {
				$save_diagnostics = "<p class='errtext'>каждая двойная кавычка в пользовательских параметрах VPN соединения должна быть парной</p>";
				$format_error = 1;
			  }
				
			# потом проверяем на пустоту одного из полей
			if ($vpnserver eq "" or $vpnusername eq "" or $vpnpwd eq "" or $vpnpsk eq "")
			  {
				$save_diagnostics =  "<p class='errtext'>необходимые поля не заполнены</p>";
			    $format_error = 1;
			  }

			# Проверка по БЕЛОМУ СПИСКУ пар "ключ значение" (Защита от Argument Injection)
			if ($vpncmd ne "" and $format_error == 0)
			  {
				require Text::ParseWords;

				my %allowed_vpn_keys = map { $_ => 1 } qw(
					ifname
					vpn.data
					connection.autoconnect
					ipv4.method
					ipv4.never-default
					ipv4.routes
					ipv4.dns
					ipv6.method
					ipv6.never-default
				);

				my @tokens = eval { Text::ParseWords::shellwords($vpncmd) };

				if ($@ or (@tokens % 2 != 0))
				  {
					$save_diagnostics = "<p class='errtext'>некорректный формат пользовательских параметров VPN соединения</p>";
					$format_error = 1;
				  }
				else
				  {
					my @rebuilt_cmd;
					for (my $i = 0; $i < @tokens; $i += 2)
					  {
						my ($param_key, $param_val) = ($tokens[$i], $tokens[$i + 1]);

						unless (defined($param_key) and $allowed_vpn_keys{$param_key})
						  {
							$save_diagnostics = "<p class='errtext'>запрещенный параметр: <strong>$param_key</strong>. Изменение настроек заблокировано.</p>";
							$format_error = 1;
							last;
						  }
						
						if (!defined($param_val) or $param_val eq "" or $param_val =~ /"/ or ($param_val =~ /^-/ and !($param_key eq "ifname" and $param_val eq "--")))
						  {
							$save_diagnostics = "<p class='errtext'>недопустимое значение для параметра <strong>$param_key</strong></p>";
							$format_error = 1;
							last;
						  }

						push @rebuilt_cmd, ($param_val eq "--") ? "$param_key --" : qq($param_key "$param_val");
					  }
					$vpncmd = join(" ", @rebuilt_cmd) unless $format_error;
				  }
			  }


			# если ошибок формата нет топишем в БД
			if ($format_error == 0 )
			  {
				# перекодируем в UTF-8 т.к. храним все в БД в этом формате 
				$vpnserver   = decode('Windows-1251', $vpnserver);  
				$vpnusername = decode('Windows-1251', $vpnusername);
				$vpnpwd      = decode('Windows-1251', $vpnpwd);     
				$vpnpsk      = decode('Windows-1251', $vpnpsk);    
				$vpncmd      = decode('Windows-1251', $vpncmd);    

				# далее пишем все в БД и затем удаляем текущий профиль и создаем новый
				
				# флаг ошибки SQL
				my $sql_error = 0;
						
				# собственно добавление данных VPN в БД				
				$dbh->do("INSERT OR REPLACE INTO vpn (optname, optvalue) VALUES ('vpnserver', ?)", undef, $vpnserver) or $sql_error = 1;				
				$dbh->do("INSERT OR REPLACE INTO vpn (optname, optvalue) VALUES ('vpnusername', ?)", undef, $vpnusername) or $sql_error = 1;
				
				$dbh->do("INSERT OR REPLACE INTO vpn (optname, optvalue) VALUES (?, ?)", undef, 'vpnpwd', $vpnpwd) or $sql_error = 1;
				$dbh->do("INSERT OR REPLACE INTO vpn (optname, optvalue) VALUES (?, ?)", undef, 'vpnpsk', $vpnpsk) or $sql_error = 1;


				# если vpn команда пуста то удалем данные из таблицы, а если нет то добавляем/обновляем
				if ($vpncmd ne "")
				  {
					$dbh->do("INSERT OR REPLACE INTO vpn (optname, optvalue) VALUES (?, ?)", undef, 'uservpnparams', $vpncmd) or $sql_error = 1;
				  }
				else # команда пуста
				  {
					$dbh->do("DELETE FROM vpn WHERE optname = 'uservpnparams'") or $sql_error = 1;
				  }

				# если используем VPNKI то записываем соответствующие данные в таблицу
				if ($usevpnki eq "vpnki")
				  {
					$dbh->do("INSERT OR REPLACE INTO vpn (optname,optvalue) VALUES ('vpnkiparams','yes')") or $sql_error = 1;
				  }
				else # если не используем то удаляем запись
				  {
					$dbh->do("DELETE FROM vpn WHERE optname = 'vpnkiparams'") or $sql_error = 1;
				  }

				# если запись прошла успешно переходим  к удалению профиля
				if ($sql_error == 0) 
				  {
					# сначала удаляем профиль webcontrol - ошибки не проверяем
					eval {`sudo nmcli -t con delete webcontrol 2>&1`;};

					# команда для создания профиля для VPNKI.RU (добавлен маршрут и шлюз)
					my $vpnkicmd ='ifname -- connection.autoconnect no ipv4.method auto ipv4.never-default true ipv4.routes "172.16.0.0/16 172.16.0.1" vpn.data "gateway = VPNSERVER, ipsec-enabled = yes, ipsec-psk = VPNPSK, mru = 1400, mtu = 1400, password-flags = 0, refuse-chap = yes, refuse-mschap = yes, refuse-pap = yes, require-mppe = yes, user = VPNUSERNAME, persistent = true"';
					
					# инициализируем команду, которая в результате будет исполняться
					my $cmd = "";
					
					# проверяем какую команду использовать
					if ($usevpnki eq "vpnki")
					  {
						$cmd = $vpnkicmd;
					  }
					else # пользовательская команда
					  {
						if ($vpncmd eq "")
						  {
							$cmd = $default_vpn_cmd;
						  }
						else
						  {
							$cmd = $vpncmd;
						  }
 					  }

					# заменяем в подготовленной команде все двойные кавычки на одинарные
					$cmd =~ s/"/'/g;						

					# затем заново создаем профиль webcontrol
					#my $cmd ='sudo nmcli connection add connection.id webcontrol con-name webcontrol type VPN vpn-type l2tp ifname -- connection.autoconnect no ipv4.method auto ipv4.never-default true ipv4.routes "172.16.0.0/16 172.16.0.1" vpn.data "gateway = '.$vpnserver.', ipsec-enabled = yes, ipsec-psk = '.$vpnpsk.', mru = 1400, mtu = 1400, password-flags = 0, refuse-chap = yes, refuse-mschap = yes, refuse-pap = yes, require-mppe = yes, user = '.$vpnusername.', persistent = true" vpn.secrets password='.$vpnpwd.' 2>&1';
				
					# выполняем команду	создающую профиль VPN под названием webcontrol			
					my $retVal = `sudo nmcli connection add connection.id webcontrol con-name webcontrol type VPN vpn-type l2tp $cmd 2>&1`;

					# если есть ошибки
					if ($? != 0)
					  {
						if ($retVal ne "")
						  {
							$retVal="<br><strong>".$retVal."</strong>";
						  }
								
						# выводим сообщение об ошибке
						$save_diagnostics = "<p class='errtext'>ошибка при создании профиля VPN соединения$retVal</p>";
					  }
					elsif ($retVal =~ /successfully added/)
					  {
						# затем добавляем все остальные парметры в конфигурацию vpn
						my $upd_retVal = `sudo nmcli connection modify webcontrol vpn.data 'gateway=$vpnserver , user=$vpnusername , ipsec-psk=$vpnpsk' vpn.secrets password='$vpnpwd' 2>&1`;
						
						# если есть ошибки
						if ($? != 0)
						  {
							if ($upd_retVal ne "")
							  {
								$upd_retVal="<br><strong>".$upd_retVal."</strong>";
							  }
							
							# выводим сообщение об ошибке
							$save_diagnostics = "<p class='errtext'>ошибка при записи параметров профиля VPN соединения$upd_retVal</p>";
							
							# удаляем профиль webcontrol
							eval {`sudo nmcli -t con delete webcontrol 2>&1`;};
						  }						
						else
						  {
							$save_diagnostics =  "<p class='oktext'>настройки VPN соединения успешно сохранены</p>";
						  }
					  }
				  }
				else # ошибка записи в БД
				  {
					$save_diagnostics =  "<p class='errtext'>ошибка записи настроек VPN в БД</p>";
				  }
			  }
		  }

		# инициализируем диагностику
		local $vpn_diagnostics = "";
		
		# действие - отключение VPN и его запрещение
		if ($this_subaction eq "disconnectanddisable")
		  {
			my $retVal = `sudo nmcli -t con down webcontrol 2>&1`; 

			# если выключается без ошибок или нет соединения в момент отключения
			if ($retVal =~ /successfully deactivated/ or $retVal =~ /is not an active connection/)
			  {
				$dbh->do("DELETE FROM vpn WHERE optname = 'vpn_enabled'");
			  }
		  }
		
		# действие - подключение и разрешение VPN
		if ($this_subaction eq "connectandenable")
		  {
			my $retVal =`sudo nmcli -t con up webcontrol 2>&1`;
			
			# если нет ошибки
			if ($? == 0 and $retVal =~ /successfully activated/)
			  {
				$dbh->do("INSERT OR REPLACE INTO vpn (optname,optvalue) VALUES ('vpn_enabled','yes')");
			  }
			elsif ($retVal !~ /is already active/)
			  {
				$vpn_diagnostics = "<p class='errtext'>ошибка установки VPN соединения</p><p><input class='button' type='submit' value='разрешить соединение и подключиться'></p><input type='hidden' name='subaction' value='connectandenable'>";
			  }				
		  }
 		
		# действие немедленное подключение VPN
		if ($this_subaction eq "connectvpn")		
		  {		
			if (&read_vpn_option("vpn_enabled") eq "yes")
			  {
				my $retVal =`sudo nmcli -t con up webcontrol 2>&1`;

				if ($retVal !~ /successfully activated/)
		          {
					$vpn_diagnostics = "<p class='errtext'>ошибка установки VPN соединения</p><p><input class='button button-outline' type='submit' value='запретить соединение'></p><input type='hidden' name='subaction' value='disconnectanddisable'>";
				  }
			  }
		  }	
		
		## просмотр ##
		
		# по умолчанию элементы для добавления конфигурации VPN активны
		local $controls_disabled = "";

		# предупреждение при отключении или заглушка при подключении
		local $conf_js = $form_pageloader_js;

		# сначала проверяем статус профиля webcontrol
		my $retVal = `nmcli -t --fields IP4.ADDRESS con show webcontrol 2>&1`;

		# на всякий случай преобразуем возвращаемый текст в кодировку 1251
		$retVal = encode('Windows-1251', $retVal);

		# убираем символы конца строки
		$retVal =~ s/\r+//g;
		$retVal =~ s/\n+//g;

		# если есть ошибки
		if ($? != 0)
		  {
			# если такого профиля VPN соединения нет
			if ($retVal =~ /no such connection profile/)
			  {
				# выводим сообщение
				$vpn_diagnostics ='<p><strong>профиль VPN соединения не создан</strong><br><small><br><img src="/i/info.svg" style="vertical-align:middle" height="14" width="14"> введите настройки соединения и нажмите кнопку "сохранить". Если производилось восстановление настроек, проверьте уже введенные данные и нажмите "сохранить".</small></p>';
				
				# выключаем соединение если было включено
				$dbh->do("DELETE FROM vpn WHERE optname = 'vpn_enabled'");
			  }
			else
			  {
				# если диагностика ошибки не пустая то выводим ее
				if ($retVal ne "")
				  {
					$retVal="<br><strong>".$retVal."</strong>";
				  }
			
				# выводим сообщение об ошибке
				$vpn_diagnostics ="<p class='errtext'>ошибка чтения состояния VPN соединения$retVal</p>";
			  }
		  }
		else # ошибок нет
		  {
			# проверяем разрешено ли VPN соединение
			my $vpn_enabled = &read_vpn_option("vpn_enabled");
			
			# проверяем установлено ли соединение 
			if ($retVal =~/.+:([0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3})\//)
			  {
				# выключаем все элементы настроек VPN профиля
				$controls_disabled = "disabled";
				
				# добавляем предупреждение при удалении регулятора
				my $java_script_text="ВНИМАНИЕ!\\n\\nЕсли в данный момент Вы работаете с устройством через VPN-подключение, то отключение VPN соединения приведет к ПОТЕРЕ СВЯЗИ С УСТРОЙСТВОМ. Удаленное восстановление связи невозможно!!!\\n\\nВы действительно желаете продолжить?";
				$conf_js = 'onSubmit="'."if(confirm('".$java_script_text."')){return true;}else{return false;}".'"';  
				
				my $button_text = "разорвать соединение";
			
				if ($vpn_enabled eq "yes")
				  {
					# текст в случае если vpn разрешен
					$button_text =  "разорвать и запретить соединение";
				  }
				
				# подключены - выводим IP адрес клиента
				$vpn_diagnostics = "<p class='oktext'>VPN соединение установлено<br>адрес устройства: <strong>$1</strong></p><p><input class='button button-outline' type='submit' value='".$button_text."'></p><input type='hidden' name='subaction' value='disconnectanddisable'>";
			  }
			elsif ($vpn_diagnostics eq "") # если нет ошибок 
			  {
				if ($vpn_enabled eq "yes")
				  {
					# выводим штатное сообщение об ожидании установки соединения
					$vpn_diagnostics = "<p style='margin-bottom:1.2rem'>VPN соединение настроено и разрешено<br><strong>ожидается соединение...</strong></p><p><a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=vpnconfig&subaction=connectvpn&rnd=".$rnd."'>подключиться сейчас</a></p><p><input class='button button-outline' type='submit' value='запретить соединение'></p><input type='hidden' name='subaction' value='disconnectanddisable'>";
				  }
				else
				  {
					# профиль есть, но соединение не разрешено
					$vpn_diagnostics = "<p>VPN соединение настроено, но не разрешено</p><p><input class='button' type='submit' value='разрешить соединение и подключиться'></p><input type='hidden' name='subaction' value='connectandenable'>";
				  }
			  }
		  }

		# читаем значения всех настроек VPN
		local $vpnserver   =  &read_vpn_option("vpnserver");
		local $vpnusername =  &read_vpn_option("vpnusername");
		local $vpnpwd      =  &read_vpn_option("vpnpwd");
		local $vpnpsk      =  &read_vpn_option("vpnpsk");

		# частичная защита от повреждения html интерфейса
		
		# убираем кавычки
		$vpnserver   =~ s/"+//g;
		$vpnusername =~ s/"+//g;
		$vpnpwd      =~ s/"+//g;
		$vpnpsk      =~ s/"+//g;	
	
		# убираем знак $
		$vpnserver   =~ s/\$//g;
		$vpnusername =~ s/\$//g;
			
		# заменяем символы из списка на их шестнадцетиричное представление

		# Список символов, которые нужно заменить
		my $chars = '!@#$%^&*()-_=+:;';		

		# Экранируем спецсимволы для использования в регулярном выражении
		my $pattern = quotemeta($chars);		
		
		# сама замена
		$vpnpwd =~ s/([$pattern])/'&#' . ord($1) . ';'/ge;		
		
		# сама замена
		$vpnpsk =~ s/([$pattern])/'&#' . ord($1) . ';'/ge;		
		
			
		# инициализируем отображение параметров VPN соединения
		local $vpnki_selected = "";
		local $user_selected = "";
		
		local $vpnki_show_selected = "";
		local $user_show_selected = "";
		
		local $vpncmd = "";
		
		# если используем параметры vpnki.ru
		if (&read_vpn_option("vpnkiparams") eq "yes")
		  {
			$vpnki_selected = " selected";
			$vpnki_show_selected = " - выбрано";
		  }
		else # если используем пользовательские параметры
		  {
			$user_selected = " selected";
			$user_show_selected = " - выбрано";
		  }
		  
		# читаем пользовательские VPN параметры если есть
		my $uservpnparams = &read_vpn_option("uservpnparams");
		
		if ($uservpnparams ne "")
		  {
			$vpncmd = $uservpnparams;
		  }  
		else # выводим команду по умолчанию
		  {
			$vpncmd = $default_vpn_cmd; 
		  }
		
		# вырезаем все символы, кроме разрешённых (они указаны в регулярке)
		$vpncmd =~ s/[^ \/\-_a-zA-Z0-9:.,="+]+//g;
		
		# выводим страницу настройки VPN клиента
		$action_output = join("",&ssi_include($page_templates_dir."settings_vpnclient.html"));	
	  }
    else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
elsif ($this_todo eq "about") ###### о программе ######
  {
	$action_output = join("",&ssi_include($page_templates_dir."settings_about.html"));
  }
elsif ($this_todo eq "directparamchange") ###### прямое изменение параметров ######
  {
    # проверяем права пользователя
    if ($permissions_level == 2)
      {
		# проверяем подключен ли адаптер и есть ли сигнал в шине
		my ($adapter_present, $ebus_connected) = &check_ebus_adapter_present_connected_to_ebus;

		if ($adapter_present eq "yes" and $ebus_connected eq "yes")
		  {
			# доступ к настройке только если регулятор опознан
			my $regulator_circuitname = &read_regulator_option("circuitname");

			if ($regulator_circuitname ne "") # регулятор выбран 
			  {
				# читаем базу переводов специфическую для данного регулятора - используется ниже в коде и в функции [generate_circuit_available_params_list_html]
				eval {require "./db/".$regulator_circuitname."_default_ebusd_paramnames_db.cgi";};
				
				# читаем circuitname теплогенератора
				my $heater_circuitname = &read_regulator_option("heatercircuitname");

				# инициализируем значение переменных
				local $edit_param_html = "";

				# если параметр выбран то генерируем HTML изменения параметра его текущее значение и описание
				# получаем имя устройства и значение параметра (для различных методов)
				
				# инициализируем полученное совмещенное значение
				my $paramtochange_received = "";
				
				if ($this_query_type eq "post")
				  {
					$paramtochange_received = $query->param('paramtochange');
				  }
				elsif ($this_query_type eq "get")
				  {
					$paramtochange_received = $query->url_param('paramtochange') 
				  }
						
				local ($circuitname,$paramname) = split (/;/, $paramtochange_received );

				if ($circuitname =~ /^[a-zA-Z0-9._-]+$/ and $paramname =~ /^[a-zA-Z0-9._-]+$/)				
				  {
					local $param_value = "";
					local $param_description = "";
					local $save_diag = "";

					# действие - сохранение значения параметра
					if ($this_subaction eq "setparamvalue" and $query->param('paramvalue') ne "")		
					  {
						# проверяем формат параметра на наличие русских букв
						if ($query->param('paramvalue') =~ /[а-яёА-ЯЁ$]+/)
						  {
							$save_diag = "<p class='errtext'><strong>Ошибка:</strong> недопустимый символ в значении параметра</p>";
						  }
						else # запись параметра
						  {
							# записываем параметр
							my $save_result  = &ebusctl("write -c $circuitname $paramname ".scalar $query->param('paramvalue'));
							
							# убираем возврат строки
							$save_result =~ s/\x{0a}//g;
							$save_result =~ s/</&lt;/g;
							$save_result =~ s/>/&gt;/g;

							# если при записи произошла ошибка
							if ($save_result =~/^ERR:(.+)/)
							  {
								$save_diag = "<p class='errtext'><strong>Ошибка:</strong> $1</p>";
							  }
							elsif ($save_result =~/^usage:(.+)/)
							  {
								$save_diag = "<p class='errtext'><strong>Ошибка:</strong> неверный формат данных</p>";
							  }
							  
							# задержка перед чтением параметров
							sleep(1);
						  }
					  }
					# получаем описание параметра
					my $param_description_string = &return_empty_on_error(&ebusctl("find -f -e -c $circuitname ".$paramname));
					
					# убираем возврат строки
					$param_description_string =~ s/\x{0a}//g;
					
					# в случае если в файле описании попадается контсрукция " , " (т.е. запятая в окружении двойных кавычек) то запятая заменяется на текст  this_is_comma
					# т.к. при дальнейшем разбиеннии в массив запятая в кавычках будет воспринята как разделитель
					# после разбиения каждое значение проверяется на наличие такого текста и обратно заменяется на запятую
					$param_description_string =~ s/,(?!(?:[^"]*"[^"]*")*[^"]*$)/this_is_comma/g;
					
					# получаем комментарий для параметра
					my @param_details = split(/,/, $param_description_string);

					# проводим обратную операцию по замене this_is_comma на запятую
					foreach ( @param_details )
					  {  
						$_ =~ s/this_is_comma/,/g;
						$_ =~ s/"+//g;
					  }

					# извлекаем комментарий и тип параметра
					my $ebusd_comment = $param_details[3];
					
					# заменяем символы, которые могут повредить вывод
					$ebusd_comment =~ s/</&lt;/g;
					$ebusd_comment =~ s/>/&gt;/g;
					$ebusd_comment =~ s/\x{0a}//g;
					
					if ($ebusd_comment ne "")
					  {
						$param_description = $param_description."<strong>Описание EBUSD</strong><br>".$ebusd_comment;
					  }

					# получаем дополнительное описание
					my $ebusd_additional_comments = &get_ebusd_comments_for_param($circuitname,$paramname);
					
					if ($ebusd_additional_comments ne "")
					  {
						my $br = "";
						
						if ($ebusd_comment ne "")
						  {
							$br = "<br><br>";
						  }
											
						$param_description = $param_description.$br."<strong>Комментарий EBUSD</strong>".$ebusd_additional_comments;
					  }

					# база переводов уже считана сверху

					# пытаемся получить перевод параметра хеша перевода параметров 
					my $this_translation = $param_translation{$paramname};
					
					if ($this_translation ne "")
					  {
						my $br = "";
						
						if ($ebusd_comment ne "" or $ebusd_additional_comments ne "")
						  {
							$br = "<br><br>";
						  }
						
						$param_description = $param_description.$br."<strong>Описание Webcontrol</strong><br>$this_translation";
					  }


					# получаем расшифровку для значений параметра
					my $param_values_desc = &get_param_value_description($paramname);

					if ($param_values_desc ne "")
					  {
						my $br = "";
						
						if ($ebusd_comment ne "" or $ebusd_additional_comments ne "" or $this_translation ne "")
						  {
							$br = "<br><br>";
						  }
						
						$param_description = $param_description.$br."<strong>Возможные значения</strong><br>$param_values_desc";
					  }


					# получаем значение параметра
					$param_value = &return_empty_on_error(&ebusctl("read -f -n -c $circuitname ".$paramname));

					# убираем одинарную кавычку из значения параметера
					$param_value =~ s/'+//g;	
					
					# убираем возврат строки
					$param_value =~ s/\x{0a}//g; 

					# название параметра
					local $show_paramname = "<strong>".$paramname."</strong>";

					# добавляем к параметру имя устройства
					if ($circuitname eq $regulator_circuitname)
					  {
						$show_paramname = $show_paramname."<br><small>(регулятор)</small>";
					  }
					elsif ($circuitname eq $heater_circuitname)
					  {
						$show_paramname = $show_paramname."<br><small>(теплогенератор)</small>";
					  }

					# подключаем  модуль для кодирования в методе get
					use URI::Escape;

					# формируем строку изменяемого параметра для метода get
					local $paramtochange_uri = uri_escape("$circuitname;$paramname");
					
					# формируем html для изменения значения параметра
					$edit_param_html = join("",&ssi_include($page_templates_dir."settings_directparamchange_changeparam.html")); 
				  }
				else
				  {
					# база переводов уже считана сверху
					
					# генерируем список параметров регулятора (третьим параметром функции передается сочетание "circuitname;paramname" для выбора этой записи в выпадающем списке)
					local $params_options_html = &generate_circuit_available_params_list_html($regulator_circuitname,"[Р] ", $query->url_param('selectparam'));
					
					# если есть теплогенератор то выводим его параметры
					if ($heater_circuitname ne "")  
					  {
						# добавляем список параметров для теплогенератора (третьим параметром функции передается сочетание "circuitname;paramname" для выбора этой записи в выпадающем списке)
						$params_options_html = $params_options_html.&generate_circuit_available_params_list_html($heater_circuitname,"[Т] ",$query->url_param('selectparam'));
					  }
				  
					# выводим html управляющих элементов
					$edit_param_html = join("",&ssi_include($page_templates_dir."settings_directparamchange_selectparam.html"));
				  }

				# выводим страницу прямого изменения параметров
				$action_output = join("",&ssi_include($page_templates_dir."settings_directparamchange.html"));
			  }
			else # регулятор не выбран
			  {
				# выводим сообщение о том что регулятор не выбран
				$action_output = join("",&ssi_include($page_templates_dir."regulator_not_set.html"));
			  }
		  }
		else # либо адаптер не подключен / шина не подключена
		  {
			$action_output = join("",&ssi_include($page_templates_dir."adapter_or_ebus_error.html")); 
		  }
	  }
	else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
elsif ($this_todo eq "managesettings") ###### управление настройками webcontrol ######
  {
    # проверяем права пользователя
    if ($permissions_level == 2)
      {
		# инициализируем сообщения об ошибках
		local $load_diagnostics = "";
		local $reset_diagnostics = "";
 		
		# восстановление настроек 
		if ($this_subaction eq "restoresettings")	
		  {
			# читаем список файлов из директории экспорта настроек регулятора
			my @param_export_files = &read_subfile_names($param_export_files_dir); 

			# флаг запущенной процедуры экспорта
			my $export_in_progress = 0;
						
			# в цикле проверяем нет ли процедуры экспорта (по наличию файла с расширением .export)
			foreach my $filename (sort @param_export_files)
			  {
				if ($filename =~/\.export$/)
				  {
					$export_in_progress = 1;
					last;
				  }
			  }
					
			if ($export_in_progress == 1)
			  {
				$load_diagnostics = "<p class='errtext'><strong>Процедура восстановления отменена</strong> т.к. происходит экспорт настроек регулятора</p>";
			  }
			else # нет экспорта - выполняем восстановление
			  {
				# если файл не выбран
				if ($query->upload("restore_settings") eq "")
				  {
					$load_diagnostics = "<p class='errtext'><strong>Ошибка:</strong> не выбран файл настроек</p>";
				  }
				elsif (lc($query->param("restore_settings")) !~ /\.db$/) # проверка расширения
				  {
					$load_diagnostics = "<p class='errtext'><strong>Ошибка:</strong> неверный тип файла настроек</p>";
				  }
				else # пытаемся открыть файл на запись и записать поток
				  {
					# читаем содержимое файла в переменную
					binmode $fh;
					$fh = $query->upload("restore_settings");

					@fc = <$fh>;
					$fcc = join("",@fc);
					undef @fc;

					if ($fcc eq "")
					  {
						$load_diagnostics = "<p class='errtext'><strong>Ошибка:</strong> пустой файл настроек</p>";
					  }
					else # файл настроек не пуст
					  {
						# по умолчанию влаг успешного сохранения выставлен
						my $success_save = 1;  

						# добавление файла
						open(FILE, ">$sql_db_load") or $success_save = 0;
						binmode FILE;
						print FILE $fcc or $success_save = 0;
						close FILE;
						
						# если файл успешно открыт
						if ($success_save == 1)
						  {
							# сначала тестируем файл базы на правильный формат
							my $test_result = `sudo sqlite3 $sql_db_load "PRAGMA integrity_check"`;
							
							# убираем возврат строки
							$test_result =~ s/\x{0a}//g; 

							# если нет ошибки
							if ($? == 0 and $test_result eq "ok")
							  {
								# создаем таблицы, отсутствующие в файле загрузки (таблицы создаются без данных)
								eval {`sudo sqlite3 $sql_db_load ".timeout 1000" ".read $sql_code_default"`;};
								
								# производим процесс восстановления рабочей базы из файла загрузки 
								eval {`sudo sqlite3 $sql_db ".timeout 1000" ".restore $sql_db_load"`;};

								# выключаем VPN чтобы можно было заново настроить профиль
								$dbh->do("DELETE FROM vpn WHERE optname = 'vpn_enabled'");

								# отключаем VPN соединение
								eval {`sudo nmcli -t con down webcontrol 2>&1`;}; 

								# удаляем профиль webcontrol - ошибки не проверяем
								eval {`sudo nmcli -t con delete webcontrol 2>&1`;};

								# выключаем Wi-Fi адаптер
								eval {`sudo nmcli radio wifi off 2>&1`;};

								# удаляем профиль webcontrolwifi - ошибки не проверяем
								eval {`sudo nmcli -t con delete webcontrolwifi 2>&1`;};

								# уведомление об ошибке при изменении часового пояса
								my $tz_set_err = "";

								# читаем из базы значение часового пояса
								my $new_tz = &read_notifications_option("current_tz"); 
								
								# если значение не пустое то меняем часовой пояс на значение из базы
								if ($new_tz =~ /^[A-Z][a-zA-Z_-]+(?:\/[A-Z][a-zA-Z_-]+){0,2}$/)
								  {
									# собственно установка нового часового пояса
									my $result = `sudo timedatectl set-timezone '$new_tz' 2>&1`;

									# если ошибка при установке часового пояса
									if ($? != 0 or $result ne "")
									  {
										$tz_set_err = "<p class='errtext'><img src='/i/error.svg' height='12' width='12'>&nbsp;&nbsp;<small><strong>ВНИМАНИЕ!</strong><br>Не удалось восстановить настройки часового пояса. После завершения процедуры восстановления проверьте настройки часового пояса в соответствующем разделе.</small></p>";
									  }	
								  }
								
								# выводим сообщение о завершении восстановления настроек
								$load_diagnostics = $tz_set_err."<p class='oktext'><strong>Востановление настроек завершено</strong>.<br><a href='/'>Перезагрузите страницу</a>.</p>";
							  }
							else
							  {
								$load_diagnostics = "<p class='errtext'><strong>Ошибка</strong> при проверке файла настроек</p>";
							  }
						  }
						else # ошибка при открытии файла
						  {
							$load_diagnostics = "<p class='errtext'><strong>Ошибка:</strong> не удалось создать временный файл настроек</p>";
						  }
					  }
				  }
			  }
		  }  

		# сброс настроек 
		if ($this_subaction eq "resetsettings")	
		  {
			# сначала удаляем все файлы экспорта настроек регулятора

			# читаем список файлов из директории куда файлы сохраняются
			my @param_export_files = &read_subfile_names($param_export_files_dir); 

			# флаг запущенной процедуры экспорта
			my $export_in_progress = 0;
						
			# в цикле проверяем нет ли процедуры экспорта (по наличию файла с расширением .export)
			foreach my $filename (sort @param_export_files)
			  {
				if ($filename =~/\.export$/)
				  {
					$export_in_progress = 1;
					last;
				  }
			  }
					
			if ($export_in_progress == 1)
			  {
				$reset_diagnostics = "<p class='errtext'><strong>Процедура сброса отменена</strong> т.к. происходит экспорт настроек регулятора</p>";
			  }
			else # нет экспорта - в цикле удаляем файлы txt
			  {
				my $not_deleted_files_cnt = 0;
				
				foreach my $filename (sort @param_export_files)
				  {
					if ($filename =~/\.txt$/)
					  {
						# удаление файла
						unlink($param_export_files_dir.$filename);

						# проверка на существование файла после удаления				
						if (-e $param_export_files_dir.$filename)
						  {
							# увеличиваем счетчик неудаленных файлов
							$not_deleted_files_cnt +=1;
						  }
					  }
				  }
				
				# если есть неудаленные файлы
				if ($not_deleted_files_cnt > 0)
				  {
					$reset_diagnostics = "<p class='errtext'><strong>Процедура сброса отменена</strong> т.к. невозможно удалить файлы эскпорта ($not_deleted_files_cnt)</p>";
				  }
				else # все файлы удалены можно восстанавливать оригинальное состояние БД 
				  {
					# создаем пути к временным пустым файлам БД создающимся при выполнении SQL команд
					my $sql_db_default_tmp = $webcontrol_tmp_dir.&generate_rnd_string(15)."_default.db";
					my $sql_mq_db_default_tmp = $webcontrol_tmp_dir.&generate_rnd_string(15)."_default_mq.db";

					# далее создаем файлы заново со структурой таблиц из соответствующих SQL файлов 
					eval {`sudo sqlite3 $sql_db_default_tmp ".read $sql_code_default"`;};
					eval {`sudo sqlite3 $sql_mq_db_default_tmp ".read $sql_mq_code_default"`;};

					# производим процесс восстановления рабочей базы из файла пустой БД
					eval {`sudo sqlite3 $sql_db ".timeout 1000" ".restore $sql_db_default_tmp"`;};
					
					# производим процесс восстановления базы сообщений из файла пустой БД
					eval {`sudo sqlite3 $sql_mq_db ".timeout 1000" ".restore $sql_mq_db_default_tmp"`;};

					# отключаем VPN соединение
					eval {`sudo nmcli -t con down webcontrol 2>&1`;}; 

					# удаляем профиль webcontrol - ошибки не проверяем
					eval {`sudo nmcli -t con delete webcontrol 2>&1`;};

					# выключаем Wi-Fi адаптер
					eval {`sudo nmcli radio wifi off 2>&1`;};
										
					# удаляем профиль webcontrolwifi - ошибки не проверяем
					eval {`sudo nmcli -t con delete webcontrolwifi 2>&1`;};

					# и напоследок выключаем SSH
					&manage_ssh("off");

					# если присутствует загруженный файл настроек - то удаляем его
					if (-e $sql_db_load)
					  {
						# удаление файла
						unlink($sql_db_load);
					  }

					# если присутствует резервный файл настроек - то удаляем его
					if (-e $backup_db_file_path)
					  {
						# удаление файла
						unlink($backup_db_file_path);
					  }

					# если присутствует файл с ключем активации аварийного восстановления - то удаляем его
					if (-e $recovery_dir."recoverykey.txt")
					  {
						# удаление файла
						unlink($recovery_dir."recoverykey.txt");
					  }

					# производим удаление временных файлов и под-директорий в папке webcontrol tmp
					my $delete_pattern = $webcontrol_tmp_dir."*";
					eval {`sudo rm -rf $delete_pattern`;};

					# путь к директории с лицензией
					my $lic_delete_pattern = $webcontrol_dir."lic/*";
				
					# удаляем все файлы и поддиректории в директории с лицензиями 
					eval {`sudo rm -rf $lic_delete_pattern`;};
					
					# выводим сообщение о завершении процедуры сброса
					$reset_diagnostics = "<p class='oktext'><strong>Сброс настроек завершен</strong>.<br><a href='/'>Перезагрузите страницу</a>.</p>";					
				  }
			  }
		  }

		# выводим страницу управления настройками
		$action_output = join("",&ssi_include($page_templates_dir."settings_manage_page.html"));
	  }
	else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }	  
elsif ($this_todo eq "ebusdatabase") ###### сброс и обновление БД для обнаружения устройств ebusd ######
  {
    # проверяем права пользователя
    if ($permissions_level == 2)
      {
		# инициализируем сообщения об ошибках
		local $load_diagnostics = "";
		local $reset_diagnostics = "";
 		
		# обновление БД для обнаружения устройств 
		if ($this_subaction eq "updateconfig")	
		  {
			# выполняем обновление конфигурации и выводим результат
			$load_diagnostics = &update_ebusd_config("");
		  }  

		# восстановление исходного состояния конфигурации ebusd 
		if ($this_subaction eq "restoreconfig")	
		  {
			# проверка на существование zip файла для восстановления конфигурации				
			if (-e $ebusd_config_default_file_path)
			  {
				# файл существует - проверяем формат архива (не поврежден ли) 
				if (&check_zip_archive_extractable($ebusd_config_default_file_path) == 1)
				  {
					# инициализируем флаги ошибок
					my $delete_err = 0;
					my $extract_err = 0;
					
					# файл в порядке - можно останавливать ebusd
					eval {`sudo systemctl stop ebusd 2>&1`;};

					# удаляем все файлы конфигурации
					my $err_text = `sudo find $ebus_config_files_dir -type f -delete 2>&1`;

					# если ошибки при удалении
					if ($? != 0 or $err_text ne "")
					  {
						$delete_err = 1;
					  }

					# удаляем все поддиректории
					$err_text = `sudo find $ebus_config_files_dir -type d -delete 2>&1`;
					
					# если ошибки при удалении
					if ($? != 0 or $err_text ne "")
					  {
						$delete_err = 1;
					  }

					# далее производим разархивирование
					$err_text = `sudo unzip -uo -qq $ebusd_config_default_file_path -d $ebus_config_files_dir '*.csv' '*.inc' 2>&1`;
	
					# если ошибки
					if ($? != 0 or $err_text ne "")
					  {
						$extract_err = 1;
					  }

					# запускаем ebusd
					eval {`sudo systemctl start ebusd 2>&1`;};
					
					# выводим сообщение о завершении процедуры 
					if ($delete_err == 0 and $extract_err == 0)
					  {
						$reset_diagnostics = "<p class='oktext'><strong>Восстановление базы EBUSD завершено</strong>.<br>Воспользуйтесь программой через 10-15 секунд.</p>";	
					  }
					else # если ошибки
					  {
						my @specific_err_text=();
						
						if ($delete_err != 0) {push(@specific_err_text,"при удалении текущей конфигурации");}
						if ($extract_err != 0){push(@specific_err_text,"при разархивировании");} 
												
						$reset_diagnostics = "<p class='errtext'><strong>Ошибки при восстановлении:</strong> ".join(", ",@specific_err_text)."</p>";
					  }					
				  }	
				else
				  {
					$reset_diagnostics = "<p class='errtext'><strong>Ошибка:</strong> файл для восстановления исходного состояния базы EBUSD поврежден</p>";
				  }
			  }
			else	
			  {
				$reset_diagnostics = "<p class='errtext'><strong>Ошибка:</strong> отсутствует файл для восстановления исходного состояния базы EBUSD</p>";
			  }
		  }

		# выводим страницу управления БД ebusd
		$action_output = join("",&ssi_include($page_templates_dir."settings_manage_ebusdconfig.html"));
	  }
	else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
elsif ($this_todo eq "ebusdlogdownload") ###### вывод списка лог-файлов ebusd для скачивания ######
  {
    # проверяем права пользователя
    if ($permissions_level == 2)
      {
		# удаление устаревших лог-файлов
		if ($this_subaction eq "deleteoldlogs")		
		  {
			# производим удаление старых лог файлов ebusd 
			my $logfile_pattern = $ebusd_log_files_dir."ebusd.log.*";
			eval {`sudo rm $logfile_pattern 2>&1`;};
		  }
	
		
		# инициализируем список лог-файлов
		local $log_files_list = "<img src='/i/error.svg' width='12' height='12'><span class='errtext'> лог-файлы недоступны";
 		
		# читаем список файлов из директории 
		my @ebusd_log_files = &read_subfile_names($ebusd_log_files_dir); 

		# счетчик найденных лог-файлов
		my $found_ebusd_log_files_cnt = 0;

		# формируем список лог-файлов
		my $found_log_files_list = "";

		# подключаем нужный модуль
		use URI::Escape;

		# выводим список файлов в цикле
		foreach my $filename (sort @ebusd_log_files)
		  {
			if ($filename =~/ebusd\.log/)
			  {
				# увеличиваем счетчик найденных файлов
				$found_ebusd_log_files_cnt += 1;

				# кодируем имя файла для метода get
				my $filename_uri = uri_escape($filename);

				# добавляем файл в список найденных
				$found_log_files_list = $found_log_files_list."<img src='/i/logfile.svg' width='12' height='12' style='vertical-align:middle'>&nbsp;<a href='/cgi-bin/get_ebusd_log.cgi?file=$filename_uri&rnd=".int(rand(999999))."'>$filename</a><br>";
			  }
		  }
		
		# по умолчанию кнопка удаления старых лог-файлов неактивна
		local $disable_delete_old_logs = " disabled";
		
		# если количество файлов больше 1 (т.е. есть старые логи) то можно делать кнопку активной
		if ($found_ebusd_log_files_cnt > 1)
		  {
			$disable_delete_old_logs = "";
	      }
 		
		# если количество найденных файлов > 0 то выводим список файлов
		if ($found_ebusd_log_files_cnt > 0 )
		  {
			$log_files_list = $found_log_files_list;
		  }
		
		# выводим страницу со списком лог-файлов ebusd
		$action_output = join("",&ssi_include($page_templates_dir."settings_get_ebusdlogs.html"));
	  }
	else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
elsif ($this_todo eq "ebusdconfigedit") ###### изменение конфигурации EBUSD ######
  {
    # проверяем права пользователя
    if ($permissions_level == 2)
      {
			
		# инициализируем сообщения диагностики
		local $save_diagnostics = "";
		local $reset_diagnostics = "";

		local $ebusd_warning = "<p class='oktext'><img src='/i/ok.svg' width='12' height='12'> <small><strong>СЛУЖБА EBUSD РАБОТАЕТ</strong></small> - <a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=ebusdconfigedit&subaction=restartebusd&rnd=$rnd' onclick=".'"'."if(confirm('Перезапуск службы приводит к временной невозможности чтения и записи параметров устройств, подключенных к шине EBUS. Также будет прерван экспорт параметров регулятора, если он в этот момент запущен.\\n\\nДАННЫЕ В ПРОГРАММЕ НАЧНУТ ОТОБРАЖАТЬСЯ ПРИБЛИЗИТЕЛЬНО ЧЕРЕЗ 10-15 СЕКУНД ПОСЛЕ ПЕРЕЗАПУСКА.')){return true;}else{return false;}".'"'.">перезапустить</a></p>";

		
		# действие - перезапуск EBUSD
		if ($this_subaction eq "restartebusd")		
		  {
			# перезапускаем ebusd
			eval {`sudo systemctl restart ebusd 2>&1`;};
		  }

		
		# действие - восстановление параметров EBUSD по умолчанию (достигается копированием файла ebusd.default -> ebusd с перезаписью файла ebusd)
		if ($this_subaction eq "resetconfig")		
		  {
			# производим копирование с заменой
			my $err_text = `sudo cp $ebusd_start_config_file.default $ebusd_start_config_file 2>&1`;
	
			# если ошибка при копировании
			if ($? != 0 or $err_text ne "")
			  {
				$reset_diagnostics =  "<p class='errtext'>ошибка при восстановлении параметров EBUSD по умолчанию </p>";
			  }
			else # копирование прошло без ошибок
			  {
				# перезапускаем ebusd
				eval {`sudo systemctl restart ebusd 2>&1`;};
			  
			    # удаляем параметры запуска ebusd (если есть)
				eval {$dbh->do("DELETE FROM notifications WHERE optname='ebusd_run_opts'");};
			  
				# сообщение об успехе
				$reset_diagnostics =  "<p class='oktext'>параметры EBUSD по умолчанию успешно восстановлены</p>";
			  }
		  }


		# действие - изменение параметров
		if ($this_subaction eq "saveconfig" and $query->param('ebusdopts') ne "")		
		  {
			# инициализируем переменные и убираем опасные символы
			my $new_ebusdopts = $query->param('ebusdopts');

			# заменяем несколько пробелов на 1
			$new_ebusdopts =~ s/ +/ /g;	
			
			# убираем последний пробел
			$new_ebusdopts =~ s/ $//g;

			# убираем первый пробел
			$new_ebusdopts =~ s/^ //g;
						
			# убираем двойные кавычки
			$new_ebusdopts =~ s/"+//g;
			
			# убираем одинарную кавычку
			$new_ebusdopts =~ s/'+//g;	
			
			# убираем знаки <>
			$new_ebusdopts =~ s/<//g;
			$new_ebusdopts =~ s/>//g;

			# убираем знак вертикальной черты |
			$new_ebusdopts =~ s/\|//g;

			# убираем символы конца строки
			$new_ebusdopts =~ s/\r+//g;
			$new_ebusdopts =~ s/\n+//g;

			# после коррекции проверяем не пустое ли значение
			if ($new_ebusdopts ne "")
			  {
				# проверяем формат (чтобы не было русских букв и других опасных символов)
				if ($new_ebusdopts =~ /[^ \/\-_a-zA-Z0-9:*.=]+/)
				  {
					# выводим сообщение о недопустимых символах
					$save_diagnostics =  "<p class='errtext'>недопустимые символы в параметрах EBUSD</p>";
				  }
				else # формат параметров соответствует 
				  {
					# если необходимо учитывать значение галочки поддержки каскада 
					if ($query->param('usecheckbox') eq "yes")		
					  {
						# включаеим поддержку каскада
						if ($query->param('cascade_support') eq "yes")		
						  {
							$new_ebusdopts =~ s/--latency=[0-9]+/--latency=100000/gi;
						  }
						
						# выключаем поддержку каскада
						if ($query->param('cascade_support') ne "yes" and $new_ebusdopts =~ /--latency=100000/)		
						  {
							$new_ebusdopts =~ s/--latency=[0-9]+/--latency=100/gi;
						  }
					  }
					
					# читаем файл конфигурации в массив
					my $success_open = 1;   

					open(FILE, $ebusd_start_config_file) or $success_open = 0;
					binmode FILE;
					my @fc = <FILE>; 
					close FILE;   

					# если файл прочитан успешно просматриваем массив
					if ($success_open == 1)
					  {
						# формируем массив с новым содержимым файла конфигурации для записи
						@new_config = ();
						
						# далее в цикле ищем рабочую строку с параметрами EBUSD
						foreach my $string (@fc)
							{
								# ищем по шаблону строку с параметрами EBUSD
								if ($string =~ /^EBUSD_OPTS="(.*)"$/) 
								  {
									# полностью перезаписываем старые опции
									push (@new_config,'EBUSD_OPTS="'.$new_ebusdopts.'"'."\n");
								  }
								else # переносим остальные строки без изменения в новый файл
								  {
									push (@new_config,$string);
								  }
							}

						# оригинальное содержимое файла уже не нужно
						undef @fc;

						# далее переходим к записи нового массива во временный файл

						# флаг открытия на запись 
						$success_open = 1;   

						open(FILE, ">", $webcontrol_tmp_dir."ebusd.updated") or $success_open = 0;
						print FILE @new_config;
						close FILE;   

						# временный файл успешно записан
						if ($success_open == 1)
						  {
							# поскольку на данном этапе вероятность успешного завершения обновления конфига выше то сохраняем исходный файл конфигурации ebusd (как бы значение по умолчанию) 
							# это делается один раз - при последующих обновлениях конфигурации опреция не производится
							if (!-e $ebusd_start_config_file.".default")
							  {
								# производим копирование
								eval {`sudo cp $ebusd_start_config_file $ebusd_start_config_file.default 2>&1`;};
							  }
							
							# путь к временному файлу с измененной конфигурацией
							my $ebusd_tmp_config_file = $webcontrol_tmp_dir."ebusd.updated";
							
							# производим копирование с заменой
							my $err_text = `sudo cp $ebusd_tmp_config_file $ebusd_start_config_file 2>&1`;
					
							# если ошибка при копировании
							if ($? != 0 or $err_text ne "")
							  {
								$reset_diagnostics =  "<p class='errtext'>ошибка при копировании временного файла параметров EBUSD</p>";
							  }
							else # копирование прошло без ошибок
							  {
								# удаляем временный файл конфигурации
								eval {unlink($ebusd_tmp_config_file);};
								
								# перезапускаем ebusd
								eval {`sudo systemctl restart ebusd 2>&1`;};

								my $sql_error = 0;
								
								# собственно добавление опций запуска ebusd в таблицу notifications в БД (еще одну таблицу заводить глупо)								
								$dbh->do("INSERT OR REPLACE INTO notifications (optname, optvalue) VALUES ('ebusd_run_opts', ?)", undef, $new_ebusdopts) or $sql_error = 1;
								

								if ($sql_error == 0)
								  {
									# сообщение об успехе
									$save_diagnostics  =  "<p class='oktext'>изменение параметров EBUSD произведено успешно</p>";
								  }
								else
								  {
									# частичный успех, т.к. не могли записать параметры в БД - поэтому выводим ошибку
									$save_diagnostics =  "<p class='errtext'>изменение параметров EBUSD произведено успешно, но не удалось записать их в БД</p>";  
								  }
							  }
						  }
						else # не смогли прочитать файл конфигурации EBUSD
					      {
							$save_diagnostics =  "<p class='errtext'>ошибка при записи временного файла параметров EBUSD</p>";
					      }
					  }
					else # не смогли прочитать файл конфигурации EBUSD
					  {
						$save_diagnostics =  "<p class='errtext'>ошибка при чтении файла параметров EBUSD</p>";
					  }
				  }
			  }
		  }
		
		## просмотр ##
		
		# если ebusd не запущен, то выводим предупреждение
		my $ebusd_running = `sudo systemctl status ebusd | grep -c "active (running)" 2>&1`;
	
		chomp($ebusd_running);
	
		# если ошибка или ebusd не запущен
		if ($ebusd_running eq "0")
		  {
			$ebusd_warning =  "<p class='errtext'><img src='/i/error.svg' width='12' height='12'> <small><strong>СЛУЖБА EBUSD НЕ ЗАПУЩЕНА!</strong><br>Если перед этим были изменены параметры EBUSD, попробуйте сбросить их на значение по умолчанию.</small></p>";
		  }
		elsif ($ebusd_running ne "1")
		  {
			$ebusd_warning =  "<p class='errtext'><img src='/i/error.svg' width='12' height='12'> <small><strong>НЕ УДАЛОСЬ ОПРЕДЕЛИТЬ СОСТОЯНИЕ EBUSD!</strong></small></p>";
		  }

		# галка поддержки каскада по умолчанию снята
		local $cascade_support = "";
		
		# выключаем элементы управления изменения настроек
		local $controls_disabled = "disabled";

		# инициализируем и читаем опции запуска EBUSD
		local $ebusdopts=&read_ebusd_runoptions_config;

		# поскольку файл успшно прочитан то разрешаем изменение параметров (активируем элементы управления)
		if ($ebusdopts ne "")
		  {
			$controls_disabled = "";

			# устанавливаем галку если находим в строке параметров "--latency=100000"
			if ($ebusdopts =~/--latency=100000/)
			  {
				$cascade_support = "checked";
			  }
		  }


		# формируем HTML чекбокса (с интерполированием переменных)
		local $cascade_checkbox = "<input type='hidden' name='usecheckbox' value='yes'><p><input type='checkbox' name='cascade_support' value='yes' $cascade_support $controls_disabled>&nbsp;&nbsp;<strong>поддержка каскадного подключения</strong><br><small><strong>установите галочку если в Вашей системе присутствует каскад из теплогенераторов</strong></small></p>";
		
		# читаем опции запуска ebusd из базы 
		my $db_ebusdopts = &read_notifications_option("ebusd_run_opts"); 
		
		if ($db_ebusdopts ne "" and $ebusdopts ne "")
		  {
			if ($db_ebusdopts ne $ebusdopts)
			  {
				# выводим предупреждение
				$save_diagnostics = "<p class='errtext'><img src='/i/error.svg' height='12' width='12'>&nbsp;&nbsp;<small><strong>ВНИМАНИЕ!</strong><br>Текущие параметры работы ebusd <strong>$ebusdopts</strong> отличаются от сохраненных в настройках (приведены в поле ввода). Сравните и откорректируйте параметры, после чего нажмите ".'"изменить параметры" для синхронизации.</small></p>';
			  
				# не показываем чекбокс
				$cascade_checkbox = "";
			  }
			# переназначаем показываемые парметры данными из БД
			$ebusdopts = $db_ebusdopts;
		  }
		
		# выводим страницу изменения конфигурации EBUSD
		$action_output = join("",&ssi_include($page_templates_dir."settings_edit_ebusd_config_file.html"));	
	  }
    else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
elsif ($this_todo eq "managedatetime") ###### установка даты/времени и часового пояса устройства Webcontrol ######
  {
    # проверяем права пользователя
    if ($permissions_level == 2)
      {
		# сообщение об ошибке пустое
		local $err_message="";
		local $tz_err_message="";
		
		# изменение даты и времени устройства Webcontrol
		if ($this_subaction eq "setdatetime")
		  {
			my $new_date = $query->param('newdate');
			my $new_time = $query->param('newtime');
			
			# убираем пробелы
			$new_date =~ s/ +//g;
			$new_time =~ s/ +//g;
			
			if ($new_date ne "" and $new_time ne "") 
			  {
				# инициализируем переменные для формирования новой даты и времени
				my $this_hour = ""; 
				my $this_min = "";
				my $this_sec = "";
				
				my $this_time = "";
				
				my $day = "";
				my $month = "";
				my $year = "";

				my $this_date = "";
								
				# проверяем формат даты
				if ($new_date =~/^[0-9]{1,2}\.[0-9]{1,2}\.[0-9]{4}$/)
				  {
					# получаем день, месяц и год 
					($day,$month,$year) = split(/\./,$new_date);
			
					# подключаем модуль проверки дат
					use Date::Pcalc qw( check_date );
					
					if (check_date($year,$month,$day) == 0)
					  {
						$err_message = "<p class='errtext'>неверная дата</p>";
					  }
					else # правильная дата
					  {
						# собираем дату для изменения
						$this_date = $year."-".$month."-".$day;
						
						# проверяем формат времени
						if ($new_time =~ /^([0-9]{1,2}):([0-9]{1,2}):([0-9]{1,2})$/)
						  {
							$this_time = $1.":".$2.":".$3;
							
							$this_hour = $1; 
							$this_min = $2;
							$this_sec = $3;
							
							if ($this_hour > 23 or $this_min > 59 or $this_sec > 59)
							  {
								$err_message = "<p class='errtext'>неверное значение времени</p>";
							  }
							else
							  {
								# для ручной установки времени необходимо выключить синхронизацию через интернет
								eval {`sudo timedatectl set-ntp false 2>&1`;};

								# после выключения ntp надо сделать паузу т.к. процедура выключения занимает время 
								# и если сразу устанавливать время то появляется ошибка
								sleep 1;

								# собственно установка даты и времени
								my $result = `sudo timedatectl set-time '$this_date $this_time' 2>&1`;

								# если нет ошибки при установке даты и времени
								if ($? == 0 and $result eq "")
								  {
									$err_message = "<p class='oktext'>дата и время успешно установлены<small><br><br><strong>Обратите внимание!</strong><br>Если на момент ручной установки даты и времени у устройства есть доступ в интернет, то несмотря на ручную установку даты и времени, они будут скорректированы по данным из интернета.</small></p>";
								  }
								else
								  {
									$err_message = "<p class='errtext'>ошибка при установке даты и времени: $result</p>";
								  }	
						  
								# включаем синхронизацию через интернет обратно
								eval {`sudo timedatectl set-ntp true 2>&1`;};
							  } 
						  }
						else
						  {
							$err_message = "<p class='errtext'>неверный формат времени</p>";
						  }
					  }
				  }
				else
				  {
					$err_message = "<p class='errtext'>неверный формат даты</p>";
				  }
			  }
		  }

		# изменение часового пояса устройства Webcontrol
		if ($this_subaction eq "settimezone" and $query->param('tz_name') ne "")
		  {
			# получаем имя зоны и контрольный текст
			my ($new_tz,$control_text) = split(/;/,$query->param('tz_name'));

			# проверяем формат названия часового пояса и контрольный текст
			if ($new_tz =~ /^[A-Z][a-zA-Z_-]+(?:\/[A-Z][a-zA-Z_-]+){0,2}$/ and $control_text eq hmac_md5_hex($new_tz."controltext4tz"))
			  {
				# собственно установка нового часового пояса
				my $result = `sudo timedatectl set-timezone '$new_tz' 2>&1`;

				# если ошибка при установке часового пояса
				if ($? != 0 or $result ne "")
				  {
					$tz_err_message = "<p class='errtext'>ошибка при изменении часового пояса: $result</p>";
				  }	
				else # часовой пояс успешно установлен - записываем текущий часовой пояс в БД
				  {
					# флаг ошибки SQL
					my $sql_error = 0;
					
					# логика этой настройки такова: если опция отсутствует в БД, то часовая зона при восстановлении настроек не меняется
					# если опция есть - то при восстановлении часовой пояс меняется на значение из опции
					
					# собственно добавление данных текущего часового пояса в таблицу notifications в БД (еще одну таблицу заводить из-за одного параметра глупо)					
					$dbh->do("INSERT OR REPLACE INTO notifications (optname, optvalue) VALUES ('current_tz', ?)", undef, $new_tz) or $sql_error = 1;

					if ($sql_error != 0) 
					  {
						$tz_err_message = "<p class='errtext'>часовой пояс изменен но не записан в БД</p>";
					  }
				  }
			  }
		  }

		
		# инициализируем переменную со списком часовых зон 
		local $tz_selection = "";

		# по умолчанию выключаем кнопку
		local $disable_tz_button = " disabled";


		# получаем список часовых поясов
		my @tz_list = `sudo timedatectl list-timezones`;
		
		# убираем символ возврата из каждой строки массива
		chomp @tz_list;
							
		# если нет ошибки при получении списка часовых поясов
		if ($? == 0)
		  {
			# получаем текущий часовой пояс
			my $current_tz = `sudo timedatectl show --property=Timezone`;

			# если нет ошибки при чтении текущего часового пояса
			if ($? == 0)
			  {
				# выделяем только название часового пояса
				$current_tz = (split(/=/, $current_tz))[1];

				# убираем символ новой строки
				chomp $current_tz;

				# подключение перевода названий часовых поясов
				eval {require "./db/tz_translation.cgi";};

				# выводим все доступные часовые пояса
				foreach my $line (@tz_list)
					{
						my $selected = "";
						my $selected_text = "";
						
						my $tz_name=$line;
						
						# выводим перевод названия часового пояса
						if ($tz_translation{$line} ne "")
						  {
							$tz_name = $tz_translation{$line};
						  }
						
						if ($line eq $current_tz and $current_tz ne "")
						  {
							$selected = " selected";
							$selected_text = " - текущий";
				
							# у нас уже должен быть выбран часовой пояс - если он не выбран то значит ошибка и мы выключаем кнопку смены часового пояса
							$disable_tz_button = "";
						  }
						
						# добавляем строку в выпадающий список
						$tz_selection = $tz_selection.'<option value="'.$line.";".hmac_md5_hex($line."controltext4tz").'"'.$selected.">".$tz_name.$selected_text."</option>\n";
					}
			  }
		  }
				
		# формируем время по устройству Webcontrol
		local $webcontrol_time = sprintf("%02d", (localtime(time))[2]).":".sprintf("%02d", (localtime(time))[1]).":".sprintf("%02d", (localtime(time))[0]);
		
		# формируем дату по устройству Webcontrol
		local $webcontrol_date = sprintf("%02d", (localtime(time))[3]).".".sprintf("%02d", ((localtime(time))[4]+1)).".".sprintf("%04d", ((localtime(time))[5]+1900));
		
		# выводим страницу установки даты и времени устройства Webcontrol
		$action_output = join("",&ssi_include($page_templates_dir."settings_webcontrol_datetime.html"));	
	  }
	else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
elsif ($this_todo eq "wificonfig") ###### настройка WiFi соедимнения ######
  {
   # проверяем права пользователя
    if ($permissions_level == 2)
      {
		# проверяем работает ли wifi адаптер
		if (&check_wifi_adapter_is_working == 1)
		  {
			# инициализируем html
			local $save_diagnostics = "";
			local $wifi_on_off_html = "";
			local $wifi_controls = "";
			local $conf_js = "";
			local $wifi_network_bssid = "";
			
			# снача производим необходимые действия

			# действие - включение и выключение Wi-Fi адаптера
			# (никаких проверок состояния WiFi адаптера перед изменением не производим, т.к. если состояние при получении команды не изменено то выдача команды на смену состояния ни на что не влияет)	
			if ($this_subaction eq "disable_wifi")		
			  {
				eval {`sudo nmcli radio wifi off 2>&1`;};
			  }
			elsif ($this_subaction eq "enable_wifi")
			  {
				eval {`sudo nmcli radio wifi on 2>&1`;};
			  }

			# действие - сохранение пароля от WIFI в БД и подключение к Wi-Fi сети (с созданием профиля webcontrolwifi)
			if ($this_subaction eq "saveparams" and $query->param('wifipwd') ne "")		
			  {
				# включаем Wi-Fi адаптер (если он уже включен то ничего страшного)			
				eval {`sudo nmcli radio wifi on 2>&1`;};
				
				if ($query->param('wifi_network_bssid') =~ /^((?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2})$/)
				  {
					$wifi_network_bssid = $query->param('wifi_network_bssid');
									
					# проверка формата пароля
					$new_wifipwd = $query->param('wifipwd');

					# флаг ошибки формата
					my $format_error = 0;

					# проверяем формата пароля WiFi сети (чтобы не было русских букв)
					if ($new_wifipwd =~ /[а-яёА-ЯЁ<>"'`\|]+/)
					  {
						$save_diagnostics = "<p class='errtext'>недопустимые символы в пароле Wi-Fi</p>";
						$format_error = 1;
					  }

					# проверяем длину нового пароля
					if (length($new_wifipwd) < 8)
					  {
						$save_diagnostics =  "<p class='errtext'>пароль Wi-Fi должен быть более 8 символов</p>";
						$format_error = 1;
					  }

					# проверяем длину нового пароля
					if (length($new_wifipwd) > 100)
					  {
						$save_diagnostics =  "<p class='errtext'>пароль Wi-Fi слишком длинный</p>";
						$format_error = 1;
					  }

					# если ошибок формата нет то пытаемся подключиться, и только если успешно то заносим пароль в БД
					if ($format_error == 0 )
					  {
						# перекодируем в UTF-8 т.к. храним все в БД в этом формате 
						$new_wifipwd = decode('Windows-1251', $new_wifipwd); 
						
						# удаляем профиль webcontrolwifi - ошибки не проверяем
						eval {`sudo nmcli -t con delete webcontrolwifi 2>&1`;};
						
						# задержка после удаления - сканируем доступные сети
						eval {`sudo nmcli -t device wifi list --rescan yes > /dev/null 2>&1`;};
					
						# экранируем пароль для безопасной передачи в shell
						my $escaped_wifipwd = &escape_bash($new_wifipwd);					
					
						# активируем Wi-Fi соединение и попутно создаем профиль webcontrol						
						my $retVal = `sudo nmcli device wifi connect $wifi_network_bssid password $escaped_wifipwd name "webcontrolwifi" 2>&1`;

						# на всякий случай преобразуем возвращаемый текст в кодировку 1251
						$retVal = encode('Windows-1251', $retVal);

						# убираем символы конца строки
						$retVal =~ s/\r+//g;
						$retVal =~ s/\n+//g;

						if ($retVal =~ /Error/)
						  {
							my $additional_diag = "";
							
							if ($retVal =~ /Secrets were required, but not provided/)
							  {
								$additional_diag = "<br>(возможно указан неверный пароль)";
							  }
							
							$save_diagnostics = "<p class='errtext'>ошибка подключения к сети Wi-Fi$additional_diag<br>пароль изменен на последнее успешно использованное значение!</p>";
						  }
						elsif ($retVal =~/successfully activated/) # успешно подключились
						  {
							# флаг ошибки SQL
							my $sql_error = 0;
									
							# собственно добавление пароля Wi-Fi в таблицу VPN в БД (еще одну таблицу заводить из-за одного параметра глупо)							
							$dbh->do("INSERT OR REPLACE INTO vpn (optname, optvalue) VALUES ('wifipwd', ?)", undef, $new_wifipwd) or $sql_error = 1;							

							if ($sql_error != 0) 
							  {
								$save_diagnostics = "<p class='errtext'>ошибка записи пароля Wi-Fi в БД</p>";
							  }
						  }
						else
						  {
							$save_diagnostics = "<p class='errtext'>ошибка при выполнении подключения к Wi-Fi</p>";
						  }
					  }
				  }
				else
				  {
					$save_diagnostics = "<p class='errtext'>не выбрана сеть Wi-Fi для подключения</p>";
				  }
			  }

			# после действий переходим к показу страницы

			# проверяем включен ли Wifi адаптер
			my $wifi_state = `sudo nmcli --colors no radio wifi 2>&1`;
			
			# если адаптер включен то выставляем флаг
			if ($wifi_state =~ /enabled/)
			  {
				# пытаемся получить ip адрес WiFi соединения (из профиля webcontrolwifi) для отображения
				my $retVal = `nmcli -t --fields IP4.ADDRESS con show webcontrolwifi 2>&1`;

				# на всякий случай преобразуем возвращаемый текст в кодировку 1251
				$retVal = encode('Windows-1251', $retVal);

				# убираем символы конца строки
				$retVal =~ s/\r+//g;
				$retVal =~ s/\n+//g;
				
				my $wifi_diagnostics = "<p>IP адрес устройству не присвоен</p>";

				# добавляем предупреждение
				my $java_script_text="ВНИМАНИЕ!\\n\\nЕсли в данный момент устройство подключено только по Wi-Fi, то отключение адаптера приведет к ПОТЕРЕ СВЯЗИ С УСТРОЙСТВОМ. Удаленное восстановление связи невозможно!!!\\n\\nВы действительно желаете продолжить?";
				$conf_js = 'onSubmit="'."if(confirm('".$java_script_text."')){$pageloader_js;}else{return false;}".'"';  
				
				if ($retVal =~/.+:([0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3})\//)
				  {
					# успешно подключены - выводим IP адрес клиента
					$wifi_diagnostics = "<p class='oktext'>IP адрес устройства: <strong>$1</strong></p>";
				  }
				
				$wifi_on_off_html = $wifi_diagnostics."<input type='hidden' name='subaction' value='disable_wifi'><p><input class='button button-outline' type='submit' value='отключить Wi-Fi адаптер'></p>";

				# создаем список доступных wifi сетей
				local $wifi_network_selection_options = &generate_wifi_networks_selection_options_html($wifi_network_bssid);

				# выводим пароль Wi-Fi сети (на всякий случай преобразуем возвращаемый текст в кодировку 1251)
				local $wifipwd = encode('Windows-1251', &read_vpn_option("wifipwd"));

				# выводим html настроек wifi
				$wifi_controls = join("",&ssi_include($page_templates_dir."settings_wifi_controls.html"));
			  }
			else
			  {
				$conf_js = $form_pageloader_js;
				$wifi_on_off_html = "<p>беспроводной адаптер выключен</p><input type='hidden' name='subaction' value='enable_wifi'><p><input class='button' type='submit' value='включить Wi-Fi адаптер'></p>";
			  }

			# выводим страницу настроек WiFi
			$action_output = join("",&ssi_include($page_templates_dir."settings_wifi.html")); 
		  }
		 else # адаптер не найден или не работает
		  {
			$action_output = "<center><p class='errtext'><br><img src='/i/error.svg' height='12' width='12'> Wi-Fi адаптер не подключен или работает неправильно. Использование подключения по Wi-Fi невозможно.</p></center>";  
		  }
	  }
	else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
elsif ($this_todo eq "codeupdate") ###### обновление кода программы через файл ######
  {
    # проверяем права пользователя
    if ($permissions_level == 2)
      {
		# диагностика обновления через интернет
		local $check_diag = "";
		
		# информация об обновлении
		local $upd_info = "";
		
		# если проверяется обновление через итнернет
		if ($this_subaction eq "checkforupdates")	
		  {
			# получаем адрес обновления
			my $update_url_received = $query->param('update_url');
			
			# убираем все пробелы из адреса
			$update_url_received =~ s/ +//g;
			
			# если значение поля пусто то присваиваем значение по умолчанию
			if ($update_url_received eq "")
			  {
				$update_url_received = $default_update_url;
			  }
			
			# если адрес имеет правильный формат
			if ($update_url_received =~/^http(s)?:\/\/([\w-]+\.)+[\w-]+([\w-;,.\/?%&=]*)$/i)
			  {
				# собственно добавление адреса обновления в таблицу notifications в БД (еще одну таблицу заводить глупо)				
				eval {$dbh->do("INSERT OR REPLACE INTO notifications (optname, optvalue) VALUES ('update_url', ?)", undef, $update_url_received);};
				
				# путь к текстовому файлу с описанием изменений
				my $changelog_url = $update_url_received."/".$changelog_file;
				
				# добавляем путь до файла с информацией об обновлении
				$update_url_received = $update_url_received."&path=/".$update_data_file;
				
				# экранируем полный URL для безопасной передачи в shell
				my $full_upd_api_url = "https://cloud-api.yandex.net/v1/disk/public/resources/download?public_key=".$update_url_received;
				my $escaped_upd_api_url = &escape_bash($full_upd_api_url);
											
				# пытаемся получить url для получения файла содержащего информацию об обновлении				
				my $upd_file_url = `sudo wget -q --tries=3 --timeout=3 --no-check-certificate --output-document - $escaped_upd_api_url 2>&1`;

				# на всякий случай преобразуем возвращаемый текст в кодировку 1251
				$upd_file_url = encode('Windows-1251', $upd_file_url);
				
				# если получен ответ в формате json то получаем из него URL файла
				if ($upd_file_url =~ /"href"\:"([^"]*)/)
				  {
					# пытаемся получить URL
					my $upd_url_filtered = $1;

					# диагностика по умолчаеию - ошибка
					$check_diag = "<p class='errtext'><strong>Ошибка:</strong> не удалось получить содержимое файла с информацией об обновлении</p>";

					# если URL начинается правильно					
					if ($upd_url_filtered =~ /^https\:/)
					  {
						my $escaped_upd_url = &escape_bash($upd_url_filtered);
						my $upd_file_content = "";
						my $request_cnt = 0;
						
						# делаем макс 3 попытки 
						while ($request_cnt < 3)
						  {
							# пытаемся получить url для получения файла содержащего информацию об обновлении							
							$upd_file_content = `sudo wget -q --tries=3 --timeout=3 --no-check-certificate --output-document - $escaped_upd_url 2>&1`;

							# на всякий случай преобразуем возвращаемый текст в кодировку 1251
							$upd_file_content = encode('Windows-1251', $upd_file_content);
						
							# выходим если получен ответ
							last if ($upd_file_content ne "");
							
							# увеличиваем счетчик запросов
							$request_cnt+=1;
						  }						
						
						# проверка формата файла с информацией об обновлении
						if ($upd_file_content =~ /^([0-9]{4})\.([0-9]{2})\.([0-9]{2})\=([a-zA-Z0-9._-]+)\.zip$/)
						  {
							# присваиваем найденные год месяц число
							my $upd_year = $1*1;
							my $upd_month = $2*1;
							my $upd_day = $3*1;
							my $upd_file = $4;
							
							# подключаем модуль проверки дат
							use Date::Pcalc qw( Delta_Days check_date );

							# проверяем дату обновления					
							if (check_date($upd_year,$upd_month,$upd_day) == 1)
							  {
								# получаем день, месяц и год из версии установленной программы
								my ($year,$month,$day) = split(/\./,$webcontrol_version);
								
								# преобразуем в число
								$day = $day*1; 
								$month = $month*1;
								$year = $year*1;
								
								# сравниваем две даты (версии ПО)	
								my $daysdiff = Delta_Days($year,$month,$day,$upd_year,$upd_month,$upd_day);					

								if ($daysdiff > 0 )
								  {
									$upd_info = "<p> <span class='oktext'><strong>доступна новая версия: ".$upd_year.".". sprintf("%02d", $upd_month).".".sprintf("%02d", $upd_day)."</strong></span><br>установленная версия: $webcontrol_version<br><a href='$changelog_url'>список изменений</a> <img src='/i/extlink.svg' width='16' height='16' style='vertical-align:middle'></p>";
									$upd_info = $upd_info."<p><input class='button' type='submit' value='обновить через интернет'></p><input type='hidden' name='updfile' value='$upd_file'><input type='hidden' name='conftext' value='".hmac_md5_hex($upd_file."protectingthefilename")."'>";
								  }
								else
								  {
									$upd_info = "<p class ='oktext'><img src='/i/ok.svg' width='16' height='12'> <strong>обновления отсутствуют</strong></p>";
								  }
								
								$check_diag = "";
							  }
							else
							  {
								# изменяем диагностику по умолчанию
								$check_diag = "<p class='errtext'><strong>Ошибка:</strong> неверная информация о версии ПО</p>";
							  }
						  }
						else
						  {
							# изменяем диагностику по умолчанию
							$check_diag = "<p class='errtext'><strong>Ошибка:</strong> не удалось прочитать файл с информацией об обновлении</p>";
						  }
					  }
				  }
 				else
				  {
					$check_diag = "<p class='errtext'><strong>Ошибка:</strong> не удалось получить ссылку на файл с информацией об обновлении</p>";
				  }
			  }
		    else
			  {
				$check_diag = "<p class='errtext'><strong>Ошибка:</strong> неверный формат адреса.<br>Адрес изменен на ранее использованное значение</p>";
			  }
		  }

		# инициализируем адрес обновления
		local $update_url = &read_notifications_option("update_url");

		# если в БД нет адреса то используем значение по умолчанию
		if ($update_url eq "")
		  {
			$update_url = $default_update_url;
		  }

		# инициализируем сообщения об ошибках при обновлении с помощью zip файла
		local $update_diagnostics = "";
			
		# пытаемся получить ключ активации процедуры восстановления
        local $code_recovery_key = &get_recovery_key;		
				
		# если код активации пустой то пытаемся его создать
		if ($code_recovery_key eq "")
		  {
			# создаем код активации 
			&generate_recovery_key;

			# перечитываем ключ
			$code_recovery_key = &get_recovery_key;
		  }
		
		# если код активации не пустой и есть образы исходного состояния кода и цифровые подписи для них, то можно обновлять программный код (т.к. процедура аварийного восстановления заработает)
		if ($code_recovery_key ne "" and -e $recovery_dir."cgi-bin.tar.gz" and -e $recovery_dir."cgi-bin.tar.gz.sig" and -e $recovery_dir."html.tar.gz" and -e $recovery_dir."html.tar.gz.sig")
		  {
			# проверяем подписи файлов для восстановления
			if (&check_signature_using_sig_file($recovery_dir."cgi-bin.tar.gz.sig") == 1 and &check_signature_using_sig_file($recovery_dir."html.tar.gz.sig") == 1)
			  {
				# если начато обновление кода через файл
				if ($this_subaction eq "loadandrun")	
				  { 
					# выполняем обновление и выводим диагностику
					$update_diagnostics = &program_update("");
				  } 

				# если происходит обновление через интернет
				if ($this_subaction eq "inetupdate")	
				  { 
					# проверяем передано ли нам правильное имя файла
					if ($query->param('updfile') ne "" and $query->param('conftext') eq (hmac_md5_hex($query->param('updfile')."protectingthefilename")))
					  {
						# добавляем путь до файла с информацией об обновлении
						my $zip_update_url = $update_url."&path=/".$query->param('updfile').".zip";
					
						my $full_api_url = "https://cloud-api.yandex.net/v1/disk/public/resources/download?public_key=".$zip_update_url;
						my $escaped_api_url = &escape_bash($full_api_url);
										
						# url для загрузки файла обновления
						my $zip_download_url = "";
						
						# счетчик попыток
						my $request_cnt = 0;
						
						# делаем макс 3 попытки 
						while ($request_cnt < 3)
						  {
							# пытаемся получить url для получения zip файла обновлении
							$zip_download_url = `sudo wget -q --tries=3 --timeout=3 --no-check-certificate --output-document - $escaped_api_url 2>&1`;

							# на всякий случай преобразуем возвращаемый текст в кодировку 1251
							$zip_download_url = encode('Windows-1251', $zip_download_url);
					
							# выходим если получен ответ
							last if ($zip_download_url ne "");
							
							# увеличиваем счетчик запросов
							$request_cnt+=1;
						  }	
					
						# сообщение об ошибке по умолчанию
						$upd_info = "<p class='errtext'><strong>Ошибка:</strong> не удалось получить ссылку на загрузку файла обновления</p>"; 
						
						# если получен ответ в формате json то получаем из него URL файла
						if ($zip_download_url =~ /"href"\:"([^"]*)/)
						  {
							# пытаемся получить URL
							my $zip_download_url_filtered = $1;

							# если URL начинается правильно					
							if ($zip_download_url_filtered =~ /^https\:/)
							  {
								# локальный путь для сохранения файла из интернета
								my $save_zip_file_path = $webcontrol_tmp_dir."software_update_downloaded.zip";
								
								# экранируем аргументы для безопасной передачи в shell
								my $escaped_download_url = &escape_bash($zip_download_url_filtered);
								my $escaped_save_path    = &escape_bash($save_zip_file_path);
								
								# пытаемся скачать zip-файл								
								eval {`sudo wget -q --tries=3 --timeout=3 --no-check-certificate --output-document $escaped_save_path $escaped_download_url 2>&1`;};

								# передаем путь к загруженному файлу
								$upd_info = &program_update($save_zip_file_path);
							  }
						  }	
				      }
					else
					  {
						$upd_info = "<p class='errtext'><strong>Ошибка:</strong> неверное имя файла обновления</p>";
					  }
				  }

				# выводим страницу обновления кода программы
				$action_output = join("",&ssi_include($page_templates_dir."settings_codeupdate.html"));
			  }
			else # файлы резервной копии не прошли проверку подписи
			  {
				$action_output = "<center><p class='errtext'><br><img src='/i/error.svg' height='12' width='12'> обновление программного кода невозможно, так как не удалось подтвердить подлинность файлов для аварийного восстановления</p></center>";  
			  }
		  }
	   else # ключ активации восстановления кода и файлы резервной копии кода и/или их подписи недоступны - ошибка и обновлнеие кода запрещено
		  {
			$action_output = "<center><p class='errtext'><br><img src='/i/error.svg' height='12' width='12'> обновление программного кода невозможно, так как отсутствуют необходимые для аварийного восстановления файлы</p></center>";  
		  }
	  }
	else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
elsif ($this_todo eq "developertools") ###### инструменты разработчика ######
  {
    # проверяем права пользователя
    if ($permissions_level == 2)
      {
		# инициализируем сообщение диагностики запуска процесса перезапуска мини-ПК
		local $restart_diag = "";
		local $restart_button_text = "перезагрузить мини-пк";
		local $restart_button_class = "";
		local $restart_conf_text = "ПОДТВЕРДИТЕ ПЕРЕЗАГРУЗКУ МИНИ-ПК\\n\\nПеред подтверждением убедитесь что НЕ ПРОИЗВОДЯТСЯ: процедура обновления ПО, экспорт настроек регулятора, а также другие действия, связанные с длительным временем выполнения и записью данных!\\n\\nВ процессе перезагрузки соединение с мини-ПК будет разорвано и интерфейс программы будет недоступен. Восстановление соединения может занять несколько минут.";
		
		# производим запуск перезагрузки и отмена запущенного перезапуска
		if ($this_subaction eq "restartpc")	
		  {
			# отмена запущенного перезапуска
			if ($query->param("cancelrestart") eq "yes")	
			  {
				eval {`sudo shutdown -c`;};
			  }
			else
			  {			
				# запуск перезагрузки
				my $restart_diag_text = "";
				
				$restart_diag_text = `sudo shutdown -r +1 2>&1`;
		
				# сообщение диагностики запуска процесса перезапуска
				if ($? != 0 or $restart_diag_text !~/Reboot scheduled for/)
				  {
					$restart_diag =  "<p class='errtext'>не удалось выполнить перезагрузку</p>";
				  }
			  }
		  }
		
		# проверяем наличие файла "/shutdown/scheduled" указывающего на запланированную перезагрузку
		if (-e "/run/systemd/shutdown/scheduled")
		  {
			$restart_diag = "<input type='hidden' name='cancelrestart' value='yes'><p class='oktext'><strong>перезагрузка произойдет через 1 мин.</strong><br><a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=developertools&rnd=$rnd'>обновите страницу через несколько минут</a></p>";
			$restart_button_text = "отменить перезагрузку";
			$restart_button_class = " button-outline";
			$restart_conf_text = "ОТМЕНИТЬ ПЕРЕЗАГРУЗКУ?";
		  }
		
		# управление доступом по SSH
		if ($this_subaction eq "managessh")		
		  {
			# если выключаем ssh
			if ($query->param("ssh_action") eq "off")
			  {
				&manage_ssh("off");
			  }
			elsif ($query->param("ssh_action") eq "on") # если включаем ssh
			  {
				&manage_ssh("on");
			  }			
		  }

		# изменение интервала выполнения периодических действий
		if ($this_subaction eq "changecroninterval" and $webcontrol_crontab_file_path ne "" and $query->param('croninterval') =~ /^(5|10)$/)		
		  {
			my $cron_interval = $query->param('croninterval');
			chomp($cron_interval);
			
			# созднание/перезапись cron-файла для webcontrol
			eval {`printf "MAILTO=''\n\n*/$cron_interval * * * * root /var/www/cgi-bin/scripts/runbycron\n" | sudo tee $webcontrol_crontab_file_path 2>&1`;};
		  }
		
		# подготавливаем локальные переменные выбранного интервала выполнения 
		my $read_cron_interval = &get_webcontrol_cron_time_period_minutes;
		local $five_selected = "";
		local $ten_selected = "";
		local $show_five_selected = "";
		local $show_ten_selected = "";
	
		# выбираем в выпадающем списке тот интервал, который сейчас установлен
		if ($read_cron_interval == 5)
		  {
			$five_selected = "selected";
			$show_five_selected = " (текущий)";
		  }
		elsif ($read_cron_interval == 10)
		  {
			$ten_selected = "selected";
			$show_ten_selected = " (текущий)";
		  }
	
		# подготавливаем переменную кол-во дней с момента запуска 
		local $uptime_days = "--";

		# получаем кол-во дней с момента запуска
		my $result = `sudo awk '{print int(\$1/86400)}' /proc/uptime 2>&1`;

		# если получили количество дней
		if ($result =~/^[0-9]+$/)
		  {
			# добавляем окончание к числу дней
			$uptime_days = &generate_days_ending_text($result);
		  }	

		# подготавливаем переменные для мак адресов
		local $mac_info = "адаптеры не найдены или работают неправильно";
		
		# счытывание и показ мак адресов
		my $ethernet_mac = &get_network_adapter_mac_address("ethernet");
		my $wifi_mac = &get_network_adapter_mac_address("wifi");
		
		if ($ethernet_mac ne "")
		  {
			$mac_info = "<img src='/i/ethernet.svg' width='14' height='14'> &nbsp;$ethernet_mac";
		  }		
		
		if ($wifi_mac ne "")
		  {
			if ($ethernet_mac ne "")
			  {
				$mac_info = $mac_info."<br>";
			  }
			
			$mac_info = $mac_info."<img src='/i/wifi.svg' width='14' height='14'> &nbsp;$wifi_mac";
		  }

		# подготавливаем переменные для отображения состояния ssh
		local $ssh_control_disabled = "disabled";
		local $ssh_status = "<p class='errtext'><strong>невозможно определить состояние SSH сервиса</strong></p>";
		local $ssh_action = "";
		local $ssh_button_text = "действие недоступно";
		local $enabled_class = "";
		
		# читаем текущий статус ssh
		my $ssh_active = `sudo systemctl is-active ssh.service 2>&1`;
		my $ssh_enabled = `sudo systemctl is-enabled ssh.service 2>&1`;
		
		# убираем возврат строки
		chomp($ssh_active);
		chomp($ssh_enabled);
		
		# в зависимости от сочетания параметров присваиваем разные значения переменных
		if ($ssh_active eq "active" and $ssh_enabled eq "enabled")
		  {
			$ssh_status = "<p class='oktext'><strong>SSH - доступ включен</strong></p>";
			$ssh_control_disabled = "";
			$ssh_action = "off";
			$ssh_button_text = "выключить доступ";
			$enabled_class = " button-outline";
		  }
		
		if ($ssh_active eq "inactive" and $ssh_enabled eq "disabled")
		  {
			$ssh_status = "<p><strong>SSH - доступ выключен</strong></p>";
			$ssh_control_disabled = "";
			$ssh_action = "on";
			$ssh_button_text = "включить доступ";
		  }

		if ($ssh_active eq "active" and $ssh_enabled eq "disabled")
		  {
			$ssh_status = "<p class='oktext'><strong>SSH - доступ включен до перезагрузки устройства</strong></p>";
			$ssh_control_disabled = "";
			$ssh_action = "off";
			$ssh_button_text = "выключить доступ";
			$enabled_class = " button-outline";
		  }

		if ($ssh_active eq "inactive" and $ssh_enabled eq "enabled")
		  {
			$ssh_status = "<p><strong>SSH - доступ будет включен после перезагрузки устройства</strong></p>";
			$ssh_control_disabled = "";
			$ssh_action = "off";
			$ssh_button_text = "выключить доступ";
			$enabled_class = " button-outline";
		  }
		
		# выводим страницу с инструментами разработчика
		$action_output = join("",&ssi_include($page_templates_dir."settings_developertools.html"));
	  }
	else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
elsif ($this_todo eq "narodmoncfg") ###### настройка передачи показаний на narodmon ######
  {
   # проверяем права пользователя
    if ($permissions_level == 2)
      {
		# доступ к настройке только если регулятор опознан (читаем имя регулятора)
		my $regulator_circuitname = &read_regulator_option("circuitname");

		if ($regulator_circuitname ne "") # регулятор выбран 
		  {		
			# получаем MAC адрес ethernet адаптера
			my $ethernet_mac = &get_network_adapter_mac_address("ethernet");
			
			# если MAC адрес получен
			if ($ethernet_mac ne "")
			  {				
				# читаем circuitname теплогенератора
				my $heater_circuitname = &read_regulator_option("heatercircuitname");				
				
				# обработка действий - включение уведомлений
				if ($this_subaction eq "enable_narodmon")
				  {
					# получаем количество настроенных параметров
					my $this_narodmon_cnt = &get_number_of_narodmon_params;
					
					# если количество параметров больше 0 то можно включать отправку
					if ($this_narodmon_cnt ne "" and ($this_narodmon_cnt*1) > 0)
					  {
						# добавляем строку в таблицу опций
						$dbh->do("INSERT INTO notifications (optname,optvalue) SELECT 'narodmon_enabled','yes' WHERE NOT EXISTS(SELECT 1 FROM notifications WHERE optname = 'narodmon_enabled')");
					  }
				  }

					
				# обработка действий - выключение уведомлений
				if ($this_subaction eq "disable_narodmon")
				  {
					# удаляем разрешающую запись из БД
					$dbh->do("DELETE FROM notifications WHERE optname = 'narodmon_enabled'");
				  }
				

				### обработка параметров и показ разных страниц интерфейса (в зависимости от производимого действия) ###
				
				# обработка и показ страницы добавления параметра
				if ($this_subaction eq "add_param") 
				  {
					# проверяем подключен ли адаптер и есть ли сигнал в шине
					my ($adapter_present, $ebus_connected) = &check_ebus_adapter_present_connected_to_ebus;

					if ($adapter_present eq "yes" and $ebus_connected eq "yes")
					  {
						# получаем количество настроенных параметров
						my $this_narodmon_cnt = &get_number_of_narodmon_params;
						
						# проверяем превышено ли макс количество параметров и найден регулятор
						if ($this_narodmon_cnt ne "" and ($this_narodmon_cnt*1) < $max_narodmon_params and $regulator_circuitname ne "")
						  {
							# инициализируем значение переменных
							local $edit_param_html = "";
							
							# получаем имя устройства и значение параметра (для различных методов)
							# инициализируем полученное совмещенное значение
							my $paramtoadd_received = "";
							
							if ($this_query_type eq "post")
							  {
								$paramtoadd_received = $query->param('paramtoadd');
							  }
							elsif ($this_query_type eq "get")
							  {
								$paramtoadd_received = $query->url_param('paramtoadd') 
							  }
									
							local ($circuitname,$paramname) = split (/;/, $paramtoadd_received );

							if ($circuitname ne "" and $paramname ne "" and $circuitname =~ /^[a-zA-Z0-9._-]+$/ and $paramname =~ /^[a-zA-Z0-9._-]+$/)	
							  {
								# проверяем не добавлено ли ранее данное сочетание $circuitname,$paramname 
								if (&check_circuitname_paramname_already_added($circuitname,$paramname) == 1)
								  {
									# выводим сообщение что параметр уже добавлен
									$edit_param_html = join("",&ssi_include($page_templates_dir."settings_narodmon_addparam_already_added.html"));

									# выводим страницу добавление параметра narodmon
									$action_output = join("",&ssi_include($page_templates_dir."settings_narodmon_addparam.html"));
								  }
								else # можно добавлять новый параметр
								  {
									# флаг разрешения показа страницы добавления параметра
									my $show_setup_page = 1;

									local $add_diag = "";

									# читаем форму
									
									# инициализируем позицию компонента значения полученную из формы
									my $value_position = $query->param('value_position'); 

									# инициализируем номер функции обработки значения параметра из формы
									my $prc_function_number = $query->param('prc_function_number');  

									# инициализируем имя датчика для narodmon
									local $sensor_name = &prepaire_SAFE_text(scalar $query->param('sensor_name'),"nohtmlsigns");

									# ограничиваем длину имени датчика и переводим имя в верхний регистр
									$sensor_name = uc(substr($sensor_name,0,$max_sensor_name_length));

									# инициализируем комментарий к датчику для narodmon
									local $sensor_comment = &prepaire_SAFE_text(scalar $query->param('sensor_comment'),"nohtmlsigns");
									
									# убираем из комментария символ решетки (используется на narodmon)
									$sensor_comment =~ s/#//g;

									# убираем из комментария символ $
									$sensor_comment =~ s/\$//g;
									
									# ограничиваем длину комментария
									$sensor_comment = substr($sensor_comment,0,$max_sensor_comment_length);

									# действие - добавление параметра
									if ($query->param('start_param_adding') eq "добавить параметр" and $value_position =~/^[0-9]{1}$/ and $prc_function_number =~/^[0-9]{1}$/)		
									  {
										# проверяем формат параметров
										if ($sensor_name =~ /^[A-Z0-9]+$/)
										  {
											if ($sensor_comment ne "")
											  {
												# проверяем не повторяется ли имя датчика - если повторяется то выводим предупреждение
												if (&check_duplicate_sensorname($sensor_name) == 0) 
												  {
													# добавляем запись в таблицу
													
													# флаг ошибки SQL
													my $sql_error = 0;
													
													# перекодируем комментарий к датчику в UTF-8 для хранения в БД
													my $sensor_comment_utf = decode('Windows-1251', $sensor_comment);									
													
													# собственно добавление данных в таблицу narodmon БД													
													$dbh->do("INSERT INTO narodmon (circuitname_paramname, sensorname, sensorcomment, valueposition, prcmethod) SELECT ?, ?, ?, ?, ? WHERE NOT EXISTS(SELECT 1 FROM narodmon WHERE LOWER(circuitname_paramname) = LOWER(?)) AND NOT EXISTS(SELECT 1 FROM narodmon WHERE LOWER(sensorname) = LOWER(?)) AND (SELECT COUNT(paramid) FROM narodmon) < CAST(? AS INTEGER)", undef, $circuitname.";".$paramname, $sensor_name, $sensor_comment_utf, $value_position, $prc_function_number, $circuitname.";".$paramname, $sensor_name, $max_narodmon_params) or $sql_error = 1;

													# если ошибка то выводим сообщение
													if ($sql_error == 1)
													  {
														$add_diag = "<p class='errtext'><strong>Ошибка:</strong> не удалось записать данные в БД</p>";
													  }
													else # в случае успешного добавления показываем основную страницу настроек narodmon со списком параметров
													  {
														# убираем subaction для перехода к основной странице настроек narodmon 
														$this_subaction = "";
														
														# запрещаем показ страницы настройки
														$show_setup_page = 0; 
													  }
												  }
												else
												  {
													$add_diag = "<p class='errtext'><strong>Ошибка:</strong> такое имя датчика уже существует</p>";
												  }
											  }
											else
											  {
												$add_diag = "<p class='errtext'><strong>Ошибка:</strong> комментарий для датчика не может быть пустым</p>";
											  }
										  }
										else
										  {
											$add_diag = "<p class='errtext'><strong>Ошибка:</strong> неверный формат имени датчика</p>";
										  }
									  }
									
									# если разрешен показ страницы настройки добавляемого параметра
									if ($show_setup_page == 1)
									  {
										# вывод HTML для настройки параметра
										
										# получаем значение параметра
										local $param_value = &return_empty_on_error(&ebusctl("read -f -n -c $circuitname ".$paramname));

										# убираем возврат строки
										$param_value =~ s/\x{0a}//g; 

										if ($param_value eq "")
										  {
											$param_value ="---";
										  }

										# подключаем  модуль для кодирования в методе get
										use URI::Escape;

										# формируем строку изменяемого параметра для метода get
										local $paramtoadd_uri = uri_escape("$circuitname;$paramname");

										# читаем базу переводов специфическую для данного регулятора - используется ниже
										eval {require "./db/".$regulator_circuitname."_default_ebusd_paramnames_db.cgi";};

										# пытаемся получить перевод параметра из хеша перевода параметров 
										local $show_paramname = $param_translation{$paramname};
										
										# если нет перевода, то выводим оригинальное название параметра
										if ($show_paramname eq "")
										  {
											 $show_paramname = $paramname;
										  }

										# добавляем к параметру имя устройства
										if ($circuitname eq $regulator_circuitname)
										  {
											$show_paramname = "[Р] ".$show_paramname;
										  }
										elsif ($circuitname eq $heater_circuitname)
										  {
											$show_paramname = "[T] ".$show_paramname;
										  }
										
										# читаем предустановленные значения параметров (если есть и из формы ничего не получено)
										
										# если есть позиция в форме - она имеет приоритет, иначе читаем предустановленное значение (если есть)
										if ($value_position !~/^[0-9]{1}$/)
										  {
											# пытаемся прочесть предустановленную позицию из двумерного хэша
											$value_position = $narodmon_value_position{$circuitname}{$paramname};  
										  }
										
										# если есть номер функции в форме - он имеет приоритет, иначе читаем предустановленное значение (если есть)
										if ($prc_function_number !~/^[0-9]{1}$/)
										  {
											# пытаемся прочесть предустановленное значение номера функции обработки из двумерного хэша
											$prc_function_number = $narodmon_prc_function_number{$circuitname}{$paramname};  
										  }

										# если есть имя датчика в форме - он имеет приоритет, иначе читаем предустановленное значение (если есть)
										if ($sensor_name eq "")
										  {
											# пытаемся прочесть предустановленную имя датчика из двумерного хэша
											$sensor_name  = $narodmon_sensor_name{$circuitname}{$paramname};  
										  }
					
										
										# если есть комментарий в форме - он имеет приоритет, иначе читаем предустановленное значение (если есть)
										if ($sensor_comment eq "")
										  {
											# пытаемся прочесть предустановленную позицию из двумерного хэша
											$sensor_comment = $narodmon_sensor_comment{$circuitname}{$paramname};  
										  }
										
										# генерируем выпадающий список для выбора компонентов значения параметра
										local $component_position_selection_html = &generate_narodmon_param_value_position_selection_options($param_value,$value_position);
										
										# генерируем выпадающий список для выбора функции обработки
										local $prc_function_seection_html = &generate_narodmon_param_value_prc_functions_selection_options($prc_function_number);
										
										# показываем обработанное значение пераметра (в соотвествии с текущими настройками) для отправки на narodmon 
										local $narodmon_param_value_prc = &prepare_narodmon_param_value($param_value,$value_position);
										
										# если идет обработка зачения		
										if ($prc_function_number =~/^[0-9]{1}$/ and ($prc_function_number*1) > 0)
										  {
											# формируем название выполняемой функции
											my $func_name = "narodmon_prc_function_".$prc_function_number;
										
											# пытаемся выполнить функцию для обработки значения
											eval {$narodmon_param_value_prc = &$func_name($narodmon_param_value_prc);};
										  }						
																
										# формируем html для изменения значения параметра
										$edit_param_html = join("",&ssi_include($page_templates_dir."settings_narodmon_addparam_setupparam.html")); 
									  
										# выводим страницу добавление параметра narodmon
										$action_output = join("",&ssi_include($page_templates_dir."settings_narodmon_addparam.html"));
									  }
								  }
							  }
							else # не выбран circuitname и paramname - выводим список выбора
							  {
								
								# читаем базу переводов специфическую для данного регулятора - используется в функции [generate_circuit_available_params_list_html]
								eval {require "./db/".$regulator_circuitname."_default_ebusd_paramnames_db.cgi";};
								
								# генерируем список параметров регулятора (третьим параметром функции передается сочетание "circuitname;paramname" для выбора этой записи в выпадающем списке)
								local $params_options_html = &generate_circuit_available_params_list_html($regulator_circuitname,"[Р] ", $query->url_param('selectparam'));
								
								# если есть теплогенератор то выводим его параметры
								if ($heater_circuitname ne "")  
								  {
									# добавляем список параметров для теплогенератора (третьим параметром функции передается сочетание "circuitname;paramname" для выбора этой записи в выпадающем списке)
									$params_options_html = $params_options_html.&generate_circuit_available_params_list_html($heater_circuitname,"[Т] ",$query->url_param('selectparam'));
								  }
							  
								# выводим html управляющих элементов
								$edit_param_html = join("",&ssi_include($page_templates_dir."settings_narodmon_addparam_selectparam.html"));

								# выводим страницу добавление параметра narodmon
								$action_output = join("",&ssi_include($page_templates_dir."settings_narodmon_addparam.html"));
							  }
						  }
						else # регулятор не найден или достигнуто макс кол-во параметров = выводим основную страницу настроек narodmon
						  {
							$this_subaction = "";
						  }
					  }
					else # либо адаптер не подключен / шина не подключена
					  {
						$action_output = join("",&ssi_include($page_templates_dir."adapter_or_ebus_error.html")); 
					  }
				  }
				
				
				if ($this_subaction eq "edit_param") # действие - редактирование параметра 
				  {
					# проверяем подключен ли адаптер и есть ли сигнал в шине
					my ($adapter_present, $ebus_connected) = &check_ebus_adapter_present_connected_to_ebus;

					if ($adapter_present eq "yes" and $ebus_connected eq "yes")
					  {	
						# получение id параметри и проверка его существования
						
						# инициализируем полученное совмещенное значение
						local $paramid = "";
						
						if ($this_query_type eq "post")
						  {
							$paramid = $query->param('paramid');
						  }
						elsif ($this_query_type eq "get")
						  {
							$paramid = $query->url_param('paramid') 
						  }
						
						if (&check_narodmon_param_present($paramid) == 1)				
						  {							
							if ($query->url_param('deleteparameter') == 1 and $query->url_param('circuitname') =~ /^[a-zA-Z0-9._-]+$/ and $query->url_param('paramname') =~ /^[a-zA-Z0-9._-]+$/)
							  {
								# удаление параметра								
								$dbh->do("DELETE FROM narodmon WHERE paramid = ? AND LOWER(circuitname_paramname) = LOWER(?)", undef, $paramid, scalar($query->url_param('circuitname')).";".scalar($query->url_param('paramname')));
								
								# если количество 
								# после удаления получаем количество настроенных параметров
								my $this_narodmon_cnt = &get_number_of_narodmon_params;
						
								# если количество параметров = 0 то отключаем отправку
								if ($this_narodmon_cnt ne "" and ($this_narodmon_cnt*1) == 0)
								  {
									# удаляем разрешающую запись из БД
									$dbh->do("DELETE FROM notifications WHERE optname = 'narodmon_enabled'");			  
								  }
							  }
						  }

					
						# если параметр существует то производим вывод страницы редактирования параметра (и/или сохранение изменений - если запрошено)
						if (&check_narodmon_param_present($paramid) == 1)				
						  {
							# флаг разрешения показа страницы добавления параметра
							my $show_edit_page = 1;

							local $update_diag = "";

							# читаем значения из БД
							my ($db_circuitname_paramname,$db_sensorname,$db_sensorcomment,$db_valueposition,$db_prcmethod) = &get_narodmon_param_data($paramid);
							
							# разделяем значение из БД на необходимые параметры
							local ($circuitname,$paramname) = split (/;/, $db_circuitname_paramname);
							
							# читаем форму
							
							# инициализируем позицию компонента значения полученную из формы
							my $value_position = $query->param('value_position'); 

							# инициализируем номер функции обработки значения параметра из формы
							my $prc_function_number = $query->param('prc_function_number');  

							# инициализируем имя датчика для narodmon
							local $sensor_name = &prepaire_SAFE_text(scalar$query->param('sensor_name'),"nohtmlsigns");

							# ограничиваем длину имени датчика и переводим имя в верхний регистр
							$sensor_name = uc(substr($sensor_name,0,$max_sensor_name_length));

							# инициализируем комментарий к датчику для narodmon
							local $sensor_comment = &prepaire_SAFE_text(scalar $query->param('sensor_comment'),"nohtmlsigns");

							# убираем из комментария символ решетки (используется на narodmon)
							$sensor_comment =~ s/#//g;	
							
							# убираем из комментария символ $
							$sensor_comment =~ s/\$//g;

							# ограничиваем длину комментария
							$sensor_comment = substr($sensor_comment,0,$max_sensor_comment_length);

							# действие - сохранение изменений
							if ($query->param('save_param_changes') eq "сохранить изменения" and $value_position =~/^[0-9]{1}$/ and $prc_function_number =~/^[0-9]{1}$/)		
							  {
								# проверяем формат параметров
								if ($sensor_name =~ /^[A-Z0-9]+$/)
								  {
									if ($sensor_comment ne "")
									  {
										# проверяем не повторяется ли имя датчика (только в случае если оно изменено по отношению к значению из ДБ)- если повторяется то выводим предупреждение
										if (($db_sensorname eq $sensor_name) or ($db_sensorname ne $sensor_name and &check_duplicate_sensorname($sensor_name) == 0)) 
										  {
											# добавляем запись в таблицу
											
											# флаг ошибки SQL
											my $sql_error = 0;
											
											# перекодируем комментарий к датчику в UTF-8 для хранения в БД
											my $sensor_comment_utf = decode('Windows-1251', $sensor_comment);
											
											# собственно добавление данных в таблицу narodmon БД											
											$dbh->do("UPDATE narodmon SET sensorname = ?, sensorcomment = ?, valueposition = ?, prcmethod = ? WHERE paramid = ?", undef, $sensor_name, $sensor_comment_utf, $value_position, $prc_function_number, $paramid) or $sql_error = 1;

											# если ошибка то выводим сообщение
											if ($sql_error == 1)
											  {
												$update_diag = "<p class='errtext'><strong>Ошибка:</strong> не удалось обновить данные в БД</p>";
											  }
											else # в случае успешного обновления значений показываем основную страницу настроек narodmon со списком параметров
											  {
												# убираем subaction для перехода к основной странице настроек narodmon 
												$this_subaction = "";
												
												# запрещаем показ страницы настройки
												$show_edit_page = 0; 
											  }
										  }
										else
										  {
											$update_diag = "<p class='errtext'><strong>Ошибка:</strong> такое имя датчика уже существует</p>";
										  }
									  }
									else
									  {
										$update_diag = "<p class='errtext'><strong>Ошибка:</strong> комментарий для датчика не может быть пустым</p>";
									  }
								  }
								else
								  {
									$update_diag = "<p class='errtext'><strong>Ошибка:</strong> неверный формат имени датчика</p>";
								  }
							  }
							
							# если разрешен показ страницы настройки добавляемого параметра
							if ($show_edit_page == 1)
							  {
								# вывод HTML для настройки параметра
								
								# получаем значение параметра
								local $param_value = &return_empty_on_error(&ebusctl("read -f -n -c $circuitname ".$paramname));

								# убираем возврат строки
								$param_value =~ s/\x{0a}//g; 

								if ($param_value eq "")
								  {
									$param_value ="---";
								  }

								# читаем базу переводов специфическую для данного регулятора - используется ниже по коду
								eval {require "./db/".$regulator_circuitname."_default_ebusd_paramnames_db.cgi";};

								# пытаемся получить перевод параметра из хеша перевода параметров 
								local $show_paramname = $param_translation{$paramname};
								
								# если нет перевода, то выводим оригинальное название параметра
								if ($show_paramname eq "")
								  {
									 $show_paramname = $paramname;
								  }

								# добавляем к параметру имя устройства
								if ($circuitname eq $regulator_circuitname)
								  {
									$show_paramname = "[Р] ".$show_paramname;
								  }
								elsif ($circuitname eq $heater_circuitname)
								  {
									$show_paramname = "[T] ".$show_paramname;
								  }
								
								# читаем предустановленные значения параметров (если есть и из формы ничего не получено)
								
								# если есть позиция в форме - она имеет приоритет, иначе читаем предустановленное значение (если есть)
								if ($value_position !~/^[0-9]{1}$/)
								  {
									# пытаемся прочесть позицию c данными из БД
									$value_position = $db_valueposition; 
								  }
								
								# если есть номер функции в форме - он имеет приоритет, иначе читаем предустановленное значение (если есть)
								if ($prc_function_number !~/^[0-9]{1}$/)
								  {
									# пытаемся прочесть значение номера функции обработки из БД
									$prc_function_number = $db_prcmethod;
								  }

								# если есть имя датчика в форме - он имеет приоритет, иначе читаем предустановленное значение (если есть)
								if ($sensor_name eq "")
								  {
									# пытаемся прочесть имя датчика из БД
									$sensor_name  = $db_sensorname;  
								  }
									
								# если есть комментарий в форме - он имеет приоритет, иначе читаем предустановленное значение (если есть)
								if ($sensor_comment eq "")
								  {
									# пытаемся прочесть комментарий к имени датчика из БД
									$sensor_comment = $db_sensorcomment;   
								  }
								
								# генерируем выпадающий список для выбора компонентов значения параметра
								local $component_position_selection_html = &generate_narodmon_param_value_position_selection_options($param_value,$value_position);
								
								# генерируем выпадающий список для выбора функции обработки
								local $prc_function_seection_html = &generate_narodmon_param_value_prc_functions_selection_options($prc_function_number);
								
								# показываем обработанное значение пераметра (в соотвествии с текущими настройками) для отправки на narodmon 
								local $narodmon_param_value_prc = &prepare_narodmon_param_value($param_value,$value_position);
								
								# если идет обработка зачения		
								if ($prc_function_number =~/^[0-9]{1}$/ and ($prc_function_number*1) > 0)
								  {
									# формируем название выполняемой функции
									my $func_name = "narodmon_prc_function_".$prc_function_number;
								
									# пытаемся выполнить функцию для обработки значения
									eval {$narodmon_param_value_prc = &$func_name($narodmon_param_value_prc);};
								  }						
														
								# выводим страницу настройки параметра narodmon
								$action_output = join("",&ssi_include($page_templates_dir."settings_narodmon_editparam.html"));
							  }
						  }
						else # выводим список параметров
						  {
							$this_subaction = "";
						  }
					  }
					else # либо адаптер не подключен / шина не подключена
					  {
						$action_output = join("",&ssi_include($page_templates_dir."adapter_or_ebus_error.html")); 
					  }
				  }
				

				# при других действиях или если действие не выбрано показываем основную страницу конфигурации narodmon со списком параметров
				if ($this_subaction ne "edit_param" and $this_subaction ne "add_param") 
				  {
					# убираем двоеточия из MAC адреса
					$ethernet_mac =~ s/://g;
					
					# проверяем включена ли передача параметров
					my $narodmon_enabled = &read_notifications_option("narodmon_enabled");
					
					# читаем количество настроенных параметров для отправки на narodmon
					local $narodmon_params_cnt = &get_number_of_narodmon_params;

					# выключение элементов управления на странице
					my $disable_controls = "";
					
					# если нет настроенных параметров запрещаем передачу на narodmon
					if ($narodmon_params_cnt eq "" or $narodmon_params_cnt == 0)
					  {
						$disable_controls = " disabled";
					  }
					
					# по умолчанию элементы добавления нового праметры включены
					local $add_controls_disabled = "";

					# если превышено макс количество параметров то выключаем элементы добавления
					if ($narodmon_params_cnt eq "" or ($narodmon_params_cnt ne "" and ($narodmon_params_cnt*1) >= $max_narodmon_params))
					  {
						$add_controls_disabled = " disabled";
					  }
					
					# формируем идентификатор устройства
					local $device_mac = "WBCTRL".$ethernet_mac;

					# разрешена ли отправака параметров
					local $narodmon_state = "<p>передача значений параметров выключена</p><p><input class='button' type='submit' value='включить передачу параметров'".$disable_controls."></p><input type='hidden' name='subaction' value='enable_narodmon'>";
					
					if ($narodmon_enabled eq "yes")
						  {
							$narodmon_state = "<p class='oktext'><strong>передача значений параметров включена</strong></p><p><input class='button button-outline' type='submit' value='отключить передачу параметров'></p><input type='hidden' name='subaction' value='disable_narodmon'>";
						  }

					# читаем базу переводов специфическую для данного регулятора - используется ниже по коду
					eval {require "./db/".$regulator_circuitname."_default_ebusd_paramnames_db.cgi";};

					# выводим список выбранных параметров для отправки на narodmon
					local $narodmon_params_html = &generate_narodmon_params_list($regulator_circuitname, $heater_circuitname);
					
					
					if ($eval_limitation == 1)
					  {
						$narodmon_params_html = '<p class="errtext"><small><img src="/i/error.svg" height="12" width="12">&nbsp;&nbsp;<strong>ОГРАНИЧЕНИЕ ОЗНАКОМИТЕЛЬНОЙ ВЕРСИИ</strong><br>Независимо от количества параметров, настроенных ниже, на сервис Narodmon будет передан только один параметр, находящийся в самом верху списка.</small></p>'.$narodmon_params_html;
					  }
					
					
					# выводим основную страницу настройки narodmon
					$action_output = join("",&ssi_include($page_templates_dir."settings_narodmon.html"));
				  }
			  }
			else # не можем получить MAC адрес 
			  {
				# выводим предупреждение
				$action_output = "<center><p class='errtext'><br><img src='/i/error.svg' height='12' width='12'> невозможно сформировать идентификатор устройства, необходимый для передачи данных на Narodmon. Использование функции невозможно.</p></center>";  

				# удаляем разрешающую запись из БД
				$dbh->do("DELETE FROM notifications WHERE optname = 'narodmon_enabled'");
			  }
		  }
		else # регулятор не выбран
		  {
			# выводим сообщение о том что регулятор не выбран
			$action_output = join("",&ssi_include($page_templates_dir."regulator_not_set.html"));
		  }
	  }
	else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
elsif ($this_todo eq "extcontactmgmnt") ###### настройка управления при помощи внешнего контакта ######
  {
   # проверяем права пользователя
    if ($permissions_level == 2)
      {
		# инициализируем управляющий html вкл / выкл
		local $contactmgmnt_on_off_html = "";
		
		# инициализируем элементы управления
		local $contactmgmnt_controls = "";
		
		# сообщение диагностики
		my $diag_message ="";
		
		# читаем номер порта usb gpio устройства для считывания состояния контакта 
		my $usb_gpio_extender_port_number = &read_notifications_option("usb_gpio_extender_port_number");
		
		# действие - включение управления внешним контактом
		if ($usb_gpio_extender_port_number eq "" and $this_subaction eq "enable_extcontactmgmnt")
		  {
			# пытаемся обнаружить устройство (перебираем в цикле номера портов от 0 до 10) и выходим если получили правильный ответ от устройства
			my $port_number = 0;

			# флаг обрнаружения устройства
			my $port_number_found = 0;
			
			while ($port_number <= 10)
				{
					# если ответ от функции не пустой то значит мы нашли устройство - выходим из цикла
					if (&read_usb_gpio_inputs($port_number) ne "")
					  {
						$port_number_found = 1;
						last;
					  }
					# увеличиваем номер порта
					$port_number +=1;
				}

			# если устройство найдено
			if ($port_number_found == 1)
			  {
				# флаг ошибки БД
				my $sql_error = 0;
				
				# сохраняем номер порта в БД				
				$dbh->do("INSERT INTO notifications (optname, optvalue) SELECT 'usb_gpio_extender_port_number', ? WHERE NOT EXISTS(SELECT 1 FROM notifications WHERE optname = 'usb_gpio_extender_port_number')", undef, $port_number) or $sql_error = 1;

				# ошибка при записи в БД
				if ($sql_error == 1)
				  {
					$diag_message = "<p class='errtext'>устройство обнаружено, но произошла ошибка при записи его настроек в БД</p>";
				  }

				# вводим задержку т.к. ниже по коду мы еще раз читаем состояние устройства
				sleep 1;
			  }
			else # устройство не обранужено
			  {
				$diag_message = "<p class='errtext'>устройство не обнаружено, проверьте правильность подключения USB GPIO EXTENDER</p>";
			  }
		  }


		# если адаптер подключен 
		if ($usb_gpio_extender_port_number =~/^[0-9]{1,2}$/)
		  {
			# действие - выключение управаления внешним контактом 
			if ($this_subaction eq "disable_extcontactmgmnt")
			  {
				# удаляем строку из таблицы 
				$dbh->do("DELETE FROM notifications WHERE optname = 'usb_gpio_extender_port_number'");
			  }

			# действие - добавление действия управления 
			if ($this_subaction eq "set_input_action" and $query->param('input_num') =~/^[0-9]{1,2}$/ and $query->param('fn_num') =~/^[0-9]{1,2}$/)
			  {
				my $this_input_num = $query->param('input_num')*1;
				my $this_fn_num = $query->param('fn_num')*1;
				
				$dbh->do("INSERT INTO extcontact (input_number, enabled, laststate, prcfnid) SELECT ?, 0, 0, ? WHERE NOT EXISTS(SELECT 1 FROM extcontact WHERE input_number = ? OR prcfnid = ?)", undef, $this_input_num, $this_fn_num, $this_input_num, $this_fn_num);
			  }
		  }


		# если были действия (вкл/выкл) то перечитываем номер порта usb gpio устройства для считывания состояния контакта 
		if ($this_subaction eq "enable_extcontactmgmnt" or $this_subaction eq "disable_extcontactmgmnt")
		  {
			$usb_gpio_extender_port_number = &read_notifications_option("usb_gpio_extender_port_number");
		  }

		# производится отмена назначения действия
		if ($this_subaction eq "edit_action" and $query->url_param('input') =~/^[0-9]{1,2}$/ and $query->url_param('funcid') =~/^[0-9]{1,2}$/ and $query->url_param('deleteaction') eq "1")
		  {
			my $this_input_num = $query->url_param('input')*1;
			my $this_fn_num = $query->url_param('funcid')*1;
			
			# удаление из таблицы действий			
			$dbh->do("DELETE FROM extcontact WHERE input_number = ? AND prcfnid = ?", undef, $this_input_num, $this_fn_num);
		  
			# также удаление из таблицы настроек действий			
			$dbh->do("DELETE FROM prcfnstor WHERE input_number = ?", undef, $this_input_num);
		  }


		
		# если вызывается справка по доступным действиям
		if ($this_subaction eq "description")
		  {
			# инициализируем переменную содержащую html справки по доступным действиям для данного регулятора
			$decription_html = "";
			
			# получаем cgi имя файлов регулятора
			my $regulator_cgi_filename = &read_regulator_option("cgifilename");
			
			# регулятор выбран
			if ($regulator_cgi_filename ne "") 
			  {
				# подключаем описание доступных для данного регулятора функций обрабатывающих замыкание / размыкание контакта
				my $common_subs_fname = $regulator_cgi_filename."_common_subs";
				eval `$getcode_executable \./regulator/$common_subs_fname $checks_passed 2>/dev/null`; 
				if ($@) {warn $@;} # если ошибка то пишем в лог
			  }

			# далее выводим справку по командам из хэша
			foreach my $action_id (sort { $a <=> $b } keys %ext_contact_action_nametext)
					{
					  # читаем справочный текст по действиям из соответствующих хэшей
					  my $action_name = $ext_contact_action_nametext{$action_id};
					  my $action_desc = $ext_contact_action_desctext{$action_id};
					  					  
					  # преобразуем \n \x{0a} в <br>
					  $action_desc =~s /\n/<br>/g;
					  
					  if ($action_name ne "" and $action_desc ne "")
						{						  
						  # добавляем справку по действию
						  $decription_html = $decription_html."<p><small><strong>$action_name</strong><a name='$action_id'></a><br>$action_desc</small></p>";
						}
					}

			# если в реультате работы функции ничего не найдено то выводим соответствующее сообщение
			if ($decription_html eq "")
			  {
				$decription_html = "<p class='errtext'>Действия не найдены!</p>";
			  }
			else # добавляем в конце ссылку на страницу настройки действий
			  {
				$decription_html = $decription_html."<p><a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=extcontactmgmnt&rnd=$rnd'>вернуться к настройкам входов</a></p>";
			  }
			
			# выводим страницу с описаниями доступных действий
			$action_output = join("",&ssi_include($page_templates_dir."settings_extcontactmgmnt_description.html"));
		  }
		
		
		# если вызывается редактирование действия
		if ($this_subaction eq "edit_action") # если требуется настройка действия и указаны номер входа и номер функции
		  {
			# инициализируем переменные из формы
			local $input_received = "";
			local $funcid_received = "";

			if ($this_query_type eq "get")
			  {
				$input_received = $query->url_param('input'); 
				$funcid_received = $query->url_param('funcid');
			  }
			elsif ($this_query_type eq "post")
			  {
				$input_received = $query->param('input'); 
				$funcid_received = $query->param('funcid');
			  }
			
			if ($input_received =~/^[0-9]{1,2}$/ and $funcid_received =~/^[0-9]{1,2}$/)
			  {
				# проверяем включено или выключено действия для выбранного вывода  
				my $func_enabled  = &check_if_contact_fn_enabled($input_received, $funcid_received);

				# если получили данные по действию: действие существует
				# весь html вывод действия должен записываться в переменную $func_html
				if ($func_enabled eq "0" or $func_enabled eq "1")
				  {
					# получаем cgi имя файлов регулятора
					my $regulator_cgi_filename = &read_regulator_option("cgifilename");
			
					# регулятор выбран
					if ($regulator_cgi_filename ne "") 
					  {
						# подключаем описание функций обрабатывающих замыкание / размыкание контакта
						my $common_subs_fname = $regulator_cgi_filename."_common_subs";
						eval `$getcode_executable \./regulator/$common_subs_fname $checks_passed 2>/dev/null`; 
						if ($@) {warn $@;} # если ошибка то пишем в лог
					  }
		

					# пытаемся получить название действия из соотвествующего хеша 
					local $show_action_name = $ext_contact_action_nametext{$funcid_received};

					# если название действия пусто то заменяем на --
					if ($show_action_name eq "")
					  {
						$show_action_name = "---";
					  }

					# обрабатываем операции вкл/выкл действия
					if ($func_enabled eq "0" and $query->param('on_off_action') eq "enable")
					  {						
						$dbh->do("UPDATE extcontact SET enabled = 1, laststate = 0 WHERE input_number = ? AND prcfnid = ? AND enabled = 0", undef, $input_received, $funcid_received);
					  }					
					if ($func_enabled eq "1" and $query->param('on_off_action') eq "disable")
					  {						
						$dbh->do("UPDATE extcontact SET enabled = 0 WHERE input_number = ? AND prcfnid = ? AND enabled = 1", undef, $input_received, $funcid_received);
					  }

					# перечитываем состояние включения / выключения
					if ($query->param('on_off_action') eq "disable" or $query->param('on_off_action') eq "enable")
					  {
						$func_enabled  = &check_if_contact_fn_enabled($input_received, $funcid_received);
					  }
					
					# выводим управляющий HTML включения /выключения действия 
					local $on_off_status = "";
					local $on_off_button_html = "";
					local $on_off_action = "";

					if ($func_enabled eq "0")
				      {
						$on_off_status = "<p><strong>выполнение действия запрещено</strong></p>";
						$on_off_button_html = "<input type='submit' value='разрешить выполнение действия'>";
						$on_off_action = "enable";
					  }
					elsif($func_enabled eq "1")
					  {
						$on_off_status = "<p class='oktext'><strong>выполнение действия разрешено</strong></p>";
						$on_off_button_html = "<input type='submit' class='button-outline' value='запретить выполнение действия'>";
						$on_off_action = "disable";
					  }
					
					# переменная для вывода html кода из функции
					local $func_html = "";
					
					# выполнение кода функции показа и изменения настроек (функция должна присутствовать в файле общих функций для данного регулятора)
					# весь вывод html производится в переменную $func_html
					$func_name = "ext_contact_action_".$funcid_received."_handle_settings";
					
					# пытаемся выполнить функцию для обработки данной команды 
					eval {&$func_name;};

					# если ошибка при выполнении функции
					if ($func_html eq "")
					  {
						$func_html = "<p class='errtext'><img src='/i/error.svg' height='13' width='13'>&nbsp; настройки действия недоступны</p>";
					  }

					# выводим страницу с редактированием действия
					$action_output = join("",&ssi_include($page_templates_dir."settings_extcontactmgmnt_editaction.html"));
				  }
				else # ошибка чтения параметров - выводим страницу настройки выводов
				  {
					$this_subaction="";
				  }
			  }
			else # ошибка формата - выводим страницу настройки выводов
			  {
				$this_subaction="";
			  }
		  }
		
		
		# если действие не справка и не редактирование то выводим страницу списка и добавления действий 
		if ($this_subaction ne "edit_action" and $this_subaction ne "description")
		  {
			# если есть номер порта то читаем состояние и если оно не пусто то выводим настройки 
			if ($usb_gpio_extender_port_number =~/^[0-9]{1,2}$/)
			  {
				# выключаем заглушку загрузки
				$form_pageloader_js = "";
				
				# выводим кнопку выключения
				$contactmgmnt_on_off_html = "<input type='hidden' name='subaction' value='disable_extcontactmgmnt'><p class='oktext'><strong>управление включено</strong></p><p><input class='button button-outline' type='submit' value='отключить управление'></p>";

				# получаем интервал запуска скрипта webcontrol через cron 
				local $webcontrol_cron_interval_in_minutes = &get_webcontrol_cron_time_period_minutes;

				# формируем html состояния выходов 
				local $inputs_status_html = &generate_gpio_inputs_state_html ($usb_gpio_extender_port_number,"settings_extcontactmgmnt_controls_status.html");
				
				# инициализируем хэши, хранящие номер входа и номер функции
				my %input_number = ();
				my %prcfnid = ();
				
				# получаем cgi имя файлов регулятора
				my $regulator_cgi_filename = &read_regulator_option("cgifilename");
				
				# регулятор выбран
				if ($regulator_cgi_filename ne "") 
				  {
					# подключаем описание функций обрабатывающих замыкание / размыкание контакта
					my $common_subs_fname = $regulator_cgi_filename."_common_subs";
					eval `$getcode_executable \./regulator/$common_subs_fname $checks_passed 2>/dev/null`; 
					if ($@) {warn $@;} # если ошибка то пишем в лог
				  }
				
				
				# выводим настроенные действия из таблицы extcontact
				local $strings_html = "";
				
				my $this_sql_error = 0;

				my $sth = $dbh->prepare("SELECT input_number, enabled, prcfnid FROM extcontact ORDER BY input_number") or $this_sql_error = 1;
				$sth->execute() or $this_sql_error=1;

				if ($this_sql_error == 0)
				  {
					while(my @row = $sth->fetchrow_array())
						{
							# получаем данные из БД
							local $this_input_number = $row[0];
							my $this_enabled  = $row[1];
							local $this_fnid  = $row[2];
							
							# состояние (вкл/выкл)функции
							local $this_action_state = "не удалось определить состояние действия";
							
							if ($this_enabled == 1)
							  {
								$this_action_state = "выполнение действия <strong>РАЗРЕШЕНО</strong>";
							  }
							elsif($this_enabled == 0)
							  {
						 		$this_action_state = "выполнение действия ЗАПРЕЩЕНО";
							  }
							
							# добавляем номер входа и номер функции в хэши (чтобы пометить их как уже использованные)
							$input_number{$this_input_number} = 1;
							$prcfnid{$this_fnid} = 1;
							
							# пытаемся получить название действия из соотвествующего хеша 
							local $this_fn_name = $ext_contact_action_nametext{$this_fnid};

							# если название действия пустое
							if ($this_fn_name eq "")
							  {
								$this_fn_name = "не удалось получить название действия";
							  }
							
							# добавляем строку в таблицу       
							$strings_html=$strings_html.join("",&ssi_include($page_templates_dir."settings_extcontactmgmnt_action_string.html"));
						}
    
					$sth->finish();
				  }

				# если нет настроенных действий
				if ($strings_html eq "")
				  {
					$strings_html = "нет настроенных действий<hr style='margin-bottom: 1.6rem; margin-top:1.6rem'>";
				  }
				
				# подготавливаем и выводим выпадающие списки доступных входов и функций
				
				# список доступных для назначения входов
				local $available_inputs_selection = "";
				
				# в цикле вывожим неназначенные входы
				for (my $input_num = 6; $input_num <= 10; $input_num+=1)
				  {
					if ($input_number{$input_num} != 1)
					  {
						# добавляем строку в выпадающий список
						$available_inputs_selection = $available_inputs_selection.'<option value="'.$input_num.'">вход '.$input_num."</option>\n"; 	
					  }
				  }
				
				# список доступных для назначения действий
				local $available_fn_selection = "";
				
				# список доступных для назначения функций
				foreach my $this_fn_id (sort { $a <=> $b } keys %ext_contact_action_nametext)
					{
					  if ($prcfnid{$this_fn_id} != 1)
						  {
							# читаем справочный текст по действиям из соответствующих хэшей
							my $action_name = $ext_contact_action_nametext{$this_fn_id};
							
							if ($action_name eq "")
							  {
								$action_name = "не удалось получить название действия";
							  }
							
							# добавляем строку в выпадающий список
							$available_fn_selection = $available_fn_selection.'<option value="'.$this_fn_id.'">'.$action_name."</option>\n"; 	
						  }
					}
			
				# если оба списка пустые - то выключаем кнопку добавления
				local $disable_add_button = "";
				
				if ($available_inputs_selection eq "" or $available_fn_selection eq "")
				  {
					$disable_add_button = " disabled";
				  }
				
				# выводим состояние и настройку входов
				$contactmgmnt_controls = join("",&ssi_include($page_templates_dir."settings_extcontactmgmnt_controls.html"));
			  }
			else
			  {	
				# если нет ошибки то выводим стандартное собщение
				if ($diag_message eq "")
				  {
					$diag_message = "<p><strong>управление отключено</strong></p>";
				  }
				
				# выводим кнопку включения
				$contactmgmnt_on_off_html = $diag_message."<p><input type='hidden' name='subaction' value='enable_extcontactmgmnt'><p><input class='button' type='submit' value='включить управление'></p>";
			  }

			# выводим страницу настройки управления при помощи внешнего контакта
			$action_output = join("",&ssi_include($page_templates_dir."settings_extcontactmgmnt.html"));
		  }
	  }
	else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
elsif ($this_todo eq "licensing") ###### лицензирование ######
  {
    # проверяем права пользователя
    if ($permissions_level > 0)
      {
		# доступ к лицензированию только если регулятор опознан
		my $regulator_circuitname = &read_regulator_option("circuitname");

		if ($regulator_circuitname ne "") # регулятор выбран 
		  {	
			# удаление лицензионного ключа
			if ($this_subaction eq "deletelickey")		
			  {
				# путь к директории с лицензией
				my $delete_pattern = $webcontrol_dir."lic/*";
				
				# удаляем все файлы и поддиректории в директории с лицензиями 
				eval {`sudo rm -rf $delete_pattern`;};
			  }
			
			
			# инициализируем предупреждение о невозможности проверить лицензионный ключ для подключенного регулятора 
			local $lic_key_warning = "";
			
			# проверяем подключен ли адаптер и есть ли сигнал в шине
			my ($adapter_present, $ebus_connected) = &check_ebus_adapter_present_connected_to_ebus;
			
			# получаем идентификатор регулятора
			local $dev_identifier=$regulator_identified;
			
			# если идентификатор получен
			if ($dev_identifier ne "" and $dev_identifier ne "no" and $adapter_present eq "yes" and $ebus_connected eq "yes")
			  {
				# убираем начальный текст "15;Vaillant;"
				$dev_identifier=~ s/^15;Vaillant;/+/g;
				
				# подключаем  модуль для кодирования для mailto:
				use URI::Escape;
				
				# кодируем идентификатор устройства
				my $dev_identifier_uri = uri_escape($dev_identifier."+");
				
				$dev_identifier = "<h5><strong>Идентификатор устройства</strong></h5><p class='oktext'><small><strong>".$dev_identifier."+</strong></small></p>";
				$dev_identifier = $dev_identifier.'<p><small><img src="/i/info.svg" style="vertical-align:middle" height="14" width="14"> скопируйте идентификатор устройства, <strong>включая символы "+"</strong> и <a href="mailto:irmo@yandex.ru?subject=Webcontrol%20license%20key%20request&body=Device%20identifier%0A'.$dev_identifier_uri.'%0A">отправьте&nbsp;его&nbsp;автору</a> для получения лицензионного ключа.</small></p>';

				# производим попытку добавить лицензию
				if ($this_subaction eq "activatelic" and $query->param('activationkey') ne "")		
			      {
					my $lic_code = $query->param('activationkey');
					
					# убираем все кроме шестнадцатеричных символов
					$lic_code =~ s/[^A-Fa-f0-9]//g;

					# переводим в нижний регистр
					$lic_code = lc($lic_code);
					
					# проверяем формат
					if ($lic_code !~/^[a-f0-9]{64}$/)
					  {
						$lic_activate_error = "<p class='errtext'>неверный формат ключа</p>";
					  }
					else
					  {
						# путь к исполняемому файлу активации лицензии
						my $licactivator = $webserver_root_dir."cgi-bin/scripts/licactivator";

						# выполняем активацию
						eval {`$licactivator $lic_code 2>/dev/null`};
						
						# поскольку не перечитываем состояние активации (проверяется в eval выше по коду) задаем новый код активации на лету
						$lic_activated = $lic_code;
					  }
				  }

				# проверяем активирована ли лицензия
				if ($lic_activated ne "" and $lic_activated ne "no" and -f $webcontrol_dir."lic/".$lic_activated.".lic")
				  {
					if ($query->url_param('showlickey') eq "1")
				      {
						$lic_key = "<strong>лицензионный ключ</strong><input type='text' value='$lic_activated' name='activationkey'><br><a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=licensing&rnd=$rnd'>скрыть ключ</a>";  
				      }
					else
					  {
						$lic_key = "<a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=licensing&showlickey=1&rnd=$rnd'>показать ключ</a>";
					  }
					
					$dev_identifier = $dev_identifier."<h5 class='oktext' style='margin-bottom:1.1rem'><img src='/i/ok.svg' height='12' width='16'>&nbsp;<strong>лицензия активирована</strong></h5><p>$lic_key &nbsp;&nbsp; <a class='errtext' href='/cgi-bin/webcontrol.cgi?exec=settings&todo=licensing&subaction=deletelickey&rnd=$rnd' onclick=".'"'."if(confirm('Удалить лицензионный ключ?\\n\\nВНИМАНИЕ!\\n\\nУдаление лицензионного ключа приведет к переходу в режим ознакомительной версии. Рекомендуется сохранить лицензионный ключ перед удалением.')){return true;}else{return false;}".'"'." >удалить</a></p>";
					
					# также на лету убираем показ баннера об ознакомительной версии
					$eval_limitation = 0;
				  }
				else
				  {
					$dev_identifier = $dev_identifier.join("",&ssi_include($page_templates_dir."settings_licensing_activation_form.html"));
				  
				    # включаем показ баннера об ознакомительной версии
					$eval_limitation = 1;
					
					# если присутствует файл(ы) ключа но лицензия не активирована - то выводим предупреждение со ссылкой на перезапуск ebusd
					if ($lic_activated eq "no" and glob($webcontrol_dir."lic/*.lic"))
					  {
						$lic_key_warning = "<p class='errtext'><small><img src='/i/error.svg' height='12' width='12'>&nbsp;&nbsp;ОШИБКА ПРОВЕРКИ ЛИЦЕНЗИИ<br>текущий идентификатор устройства не соответствует сохраненному лицензионному ключу. Если регулятор не менялся, то для устранения ошибки попробуйте <a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=ebusdconfigedit&rnd=$rnd'>перезапустить</a> службу EBUSD.</small></p>";
					  }
				  }
			  }
			else
			  {
				$dev_identifier = "<p class='errtext'><small><img src='/i/error.svg' height='12' width='12'>&nbsp;&nbsp;ПРОВЕРКА СОСТОЯНИЯ ЛИЦЕНЗИИ НЕВОЗМОЖНА<br>отсутствует доступ к регулятору</small><br><br><a class='button' href='/cgi-bin/webcontrol.cgi?exec=settings&todo=ebusdiag&rnd=$rnd'>перейти к диагностике</a></p>";
			  }
			
			# выводим страницу лицензирования
			$action_output = join("",&ssi_include($page_templates_dir."settings_licensing.html"));
		  }
		else # регулятор не выбран
		  {
			# выводим сообщение о том что регулятор не выбран
			$dev_identifier = "<p class='errtext'><small><img src='/i/error.svg' height='12' width='12'>&nbsp;&nbsp;ОТОБРАЖЕНИЕ СОСТОЯНИЯ ЛИЦЕНЗИИ НЕДОСТУПНО<br>регулятор не выбран</small><br><br><a class='button' href='/cgi-bin/webcontrol.cgi?exec=settings&todo=ebussetregulatorandopts&rnd=$rnd' $link_pageloader_js>перейти к поиску оборудования</a></p>";
			
			# выводим страницу лицензирования
			$action_output = join("",&ssi_include($page_templates_dir."settings_licensing.html"));
		  }
	  }
	else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
elsif ($this_todo eq "syspressnotify") ###### настройка уведомлений при выходе давления теплоносителя из заданного диапазона ######
  {
    # проверяем права пользователя
    if ($permissions_level == 2)
      {
		# сообщение об ошибке
		local $err_message = "";

		# если происходит сохранение изменений
		if ($this_subaction eq "updatesettings")
		  {
			# проверяем состояние галочки (если выключена то удаляем опцию)
			if ($query->param('syspress_notif_enabled') ne "yes")
			  {
				# удаляем разрешающую запись из БД
				eval {$dbh->do("DELETE FROM notifications WHERE optname = 'syspress_notif_enabled'");};
			  }

			# присваиваем значения нижней и верхней границы диапазона
			my $new_low_value  = int($query->param('syspress_low')*1); 
			my $new_high_value = int($query->param('syspress_high')*1);

			# проверяем значения нижней и верхней границы диапазона
			if ($new_low_value < 6 or $new_low_value > 30)
			  {
				$err_message = "<p class='errtext'><strong>Ошибка:</strong> неверно указано значение нижней границы диапазона</p>";
			  }
			elsif ($new_high_value < 6 or $new_high_value > 30)
			  {
				$err_message = "<p class='errtext'><strong>Ошибка:</strong> неверно указано значение верхней границы диапазона</p>";
			  }
			elsif (($new_high_value - $new_low_value) < (int($syspress_range*10)))
			  {
				$err_message = "<p class='errtext'><strong>Ошибка:</strong> значение верхней границы диапазона должно быть выше значения нижней границы диапазона не менее чем на $syspress_range бара</p>";
			  }
			else # все проверки успешно завершились
			  {
				# записываем значения нижней и верхней границы диапазона
				
				# флаг ошибки БД
				my $sql_error = 0;
				
				$dbh->do("INSERT OR REPLACE INTO notifications (optname, optvalue) VALUES ('syspress_low', ?)", undef, $new_low_value) or $sql_error = 1;

				if ($sql_error == 0)
				  {					
					$dbh->do("INSERT OR REPLACE INTO notifications (optname, optvalue) VALUES ('syspress_high', ?)", undef, $new_high_value) or $sql_error = 1;
				  
					# если ошибка 
					if ($sql_error == 1)
					  {
						$err_message = "<p class='errtext'><strong>Ошибка:</strong> не удалось сохранить настройки</p>";
					  }
					elsif ($query->param('syspress_notif_enabled') eq "yes")
					  {
						# добавляем или обновляем состояния опции
						eval {$dbh->do("INSERT OR REPLACE INTO notifications (optname,optvalue) VALUES ('syspress_notif_enabled','yes')");};
					  }
				  }
			  }
		  }


		# читаем нижнюю и верхнюю границу диапазона и сразу генерируем выпадающие списки
		local $syspress_low_selection  = &generate_syspress_selection_html(&read_notifications_option("syspress_low"));
		local $syspress_high_selection = &generate_syspress_selection_html(&read_notifications_option("syspress_high"));
		
		# по умолчанию опция уведомления выключена
		local  $syspref_notif_enabled  = "";

		# устанавливаем галочку если уведомления включены
		if (&read_notifications_option("syspress_notif_enabled") eq "yes")
		  {
			$syspref_notif_enabled  = "checked";

			# добавляем предупреждение о невозможности работы этой функции если галочка установлена, но взаимодействие через телеграм выключено 
			if (&read_notifications_option("notifications_enabled") ne "yes")
			  {
				$err_message = $err_message."<p class='errtext'><small><img src='/i/infoor.svg' style='vertical-align:middle' height='14' width='14'> <strong>уведомления через Telegram не будут отправляться, т.к. взаимодействие через Telegram <a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=notifications&rnd=$rnd'>выключено</a></strong></small></p>";
			  }
			
			# добавляем предупреждение о недоступности NTFY, если галочка установлена, но взаимодействие с NTFY выключено
			if (&read_notifications_option("ntfy_interaction_enabled") ne "yes")
			  {
				$err_message = $err_message."<p class='errtext'><small><img src='/i/infoor.svg' style='vertical-align:middle' height='14' width='14'> <strong>уведомления через NTFY сервис не будут отправляться, т.к. взаимодействие через NTFY <a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=ntfy&rnd=$rnd'>выключено</a></strong></small></p>";
			  }
		  }
		
		# выводим страницу настроек уведомления о выходе давления за диапазон
		$action_output = join("",&ssi_include($page_templates_dir."settings_syspressnotif_config.html"));
	  }
	else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
elsif ($this_todo eq "smsnotify") ###### настройка отправки СМС уведомлений при аварии ######
  {
    # проверяем права пользователя
    if ($permissions_level == 2)
      {
		# сообщения об ошибке
		local $err_message = "";
		local $api_key_err_message = "";

		# API-ключ 
		local $api_key = "";
		
		# баланс счета
		local $sms_balance = "---";

		# по умолчанию элементы управления включены
		local $disable_controls = "disabled";

		# стоимость отправки смс на номера телефонов 
		local $phone1_smsprice = "";
		local $phone2_smsprice = "";

		# массив флагов ошибок номера 1 и 2
		my @phone_errors=();
		
		# добавление токена и изменение опции уведомлений телеграм пользователей при изменении настроек системы через телеграм
		if ($this_subaction eq "saveapikey")
		  {
			# читаем новый ключ API
			my $new_api_key = $query->param('api_key');

			# если ключ пустой то удаляем его
			if ($new_api_key eq "")
			  {
				# удаляем строку из таблицы
				eval {$dbh->do("DELETE FROM notifications WHERE optname = 'sms_apikey'");};
				
				# перечитываем ключ т.к. он мог измениться
				$api_key = &read_notifications_option("sms_apikey");
			  }
			else
			  {
				# убираем все за исключением A-Z0-9 
				$new_api_key =~ s/[^A-Z0-9]//g;

				# проверяем формат токена
				if ($new_api_key =~/^[A-Z0-9]{64}$/) # если формат токена правильный
				  {
					# проверяем подключение к smspilot с таким ключем
					
					# читаем баланс пользователя
					my (undef, $this_error) = &smspilot_api($new_api_key, "balance");

					# если ошибок нет - выводим баланс 
					if ($this_error eq "")
					  {
						# добавляем или обновляем информацию о токене						
						eval {$dbh->do("INSERT OR REPLACE INTO notifications (optname, optvalue) VALUES ('sms_apikey', ?)", undef, $new_api_key);};
						
						# перечитываем ключ т.к. он мог измениться
						$api_key = &read_notifications_option("sms_apikey");
					  }
					else # ошибка чтения баланса
					  {
						# выводим ошибку
						$api_key_err_message = "<p class='errtext'>".$this_error."</p>";
						
						# временно показываем неправильный ключ 
						$api_key = $new_api_key;
					  }
				  }
				else
				  {
					$api_key_err_message ="<p class='errtext'>неверный формат API-ключа</p>";
					
					# временно показываем неправильный ключ 
					$api_key = $new_api_key;
				  }
			  }
		  }
		else
		  {
			# читаем ключ т.к. ранее его не читали
			$api_key = &read_notifications_option("sms_apikey");
		  }		
		
		# флаг валидного ключа API
		my $apikey_valid = 1;
		
		# проверяем наличие API ключа и выводим баланс только если ключ присутствует
		if ($api_key =~/^[A-Z0-9]{64}$/)
		  {
			# читаем баланс пользователя
			($this_balance, $this_balance_error) = &smspilot_api($api_key, "balance");

			# если ошибок нет - выводим баланс 
			if ($this_balance_error eq "")
			  {
				$sms_balance = "<a href='https://smspilot.ru/?r=44063' target='_new'><strong>".$this_balance." руб.</strong></a>";
				
				# включаем органы управления
				$disable_controls = "";
			  }
			else # ошибка чтения баланса
			  {
				# выводим ошибку
				$api_key_err_message = "<p class='errtext'>".$this_balance_error."</p>";
				
				# снимаем флаг 
				$apikey_valid = 0;
			  }
		  }
		
		# если происходит отправка тестового смс и мы получили баланс от сервиса. Сравнение баланса - защита от повторного постинга (т.к. после отправки баланс должен уменьшиться)
		if ($this_subaction eq "sendtestsms" and $disable_controls eq "" and $this_balance ne "" and $this_balance eq $query->url_param('balance'))
		  {
			# читаем из формы номер номера для отправки
			my $number_to_send = $query->url_param('number');
			
			# может быть выбран либо номер 1, либо номер 2
			if ($number_to_send =~/^(1|2)$/)
			  {
				# получаем сам номер телефона 
				my $sms_number = &read_notifications_option("sms_phone".$number_to_send);
				
				# проверяем на пустой номер и отправляем sms
				if ($sms_number ne "")
				  {
					# создаем тестовое SMS сообщение 					
					my $test_message = &prepare_sms_text(((localtime(time))[5] + 1900),(sprintf("%02d", ((localtime(time))[4]+1))),(sprintf("%02d", (localtime(time))[3])),(sprintf("%02d", (localtime(time))[2])),(sprintf("%02d", (localtime(time))[1])),"---","---","---","---","---","---","---","---","---","---");
					
					# отправка смс (ключ уже ранее прочли)
					my($send_result, $send_error) = &smspilot_api($api_key, "sendsms", $sms_number, $test_message);
					
					if ($send_error ne "")
					  {
						$err_message = "<p class='errtext'><strong>Ошибка отправки SMS на номер ".$sms_number.":</strong> ".$send_error."</p>";
					  }
					else
					  {
						# получаем новый баланс из ответа
						my(undef,$balance_after) = split(/\|/, $send_result);

						# выводим новое значение баланса
						if ($balance_after ne "")
						  {
							$sms_balance = "<a href='https://smspilot.ru/?r=44063' target='_new'><strong>".$balance_after." руб.</strong></a>";
							$this_balance = $balance_after;
						  }
						
						# сообщение об успешной отправке смс
						$err_message = "<p class='oktext'>Тестовое SMS успешно отправлено на номер <strong>$sms_number</strong></p>";
					  }
				  }
			  }
		  }
		
		
		# если происходит сохранение изменений
		if ($this_subaction eq "updatesettings")
		  {
			# проверяем состояние галочки для номера 1 (если выключена то удаляем опцию) или новый номер телефона пуст
			if ($query->param('sms_phone1_enabled') ne "yes" or $query->param('sms_phone1') eq "")
			  {
				# удаляем разрешающую запись из БД
				eval {$dbh->do("DELETE FROM notifications WHERE optname = 'sms_phone1_enabled'");};
			  }

			# проверяем состояние галочки для номера 2 (если выключена то удаляем опцию) или новый номер телефона пуст
			if ($query->param('sms_phone2_enabled') ne "yes" or $query->param('sms_phone2') eq "")
			  {
				# удаляем разрешающую запись из БД
				eval {$dbh->do("DELETE FROM notifications WHERE optname = 'sms_phone2_enabled'");};
			  }
			
			
			# обработка действий с телефонными номерами

			# инициализируем счетчик телефонных номеров
			my $sms_phone_cnt = 1;
			
			# инициализируем хэш с номерами из БД	
			my %duplicate_check = ();

			# читаем все записанные в БД номера в хэш
			while ($sms_phone_cnt <= 2)
			  {
				my $this_phone = &read_notifications_option("sms_phone".$sms_phone_cnt);
				
				if ($this_phone =~/^[0-9]+$/)
				  {
					$duplicate_check{$this_phone} = 1;
				  }
				
				$sms_phone_cnt += 1;
			  }
			
			# заново устанавливаем счетчик телефонных номеров
			$sms_phone_cnt = 1;
			
			while ($sms_phone_cnt <= 2)
			  {
				# обработка телефонного номера
				if ($query->param("sms_phone".$sms_phone_cnt) ne "")
				  {
					# читаем новый номер из формы
					my $new_sms_phone = $query->param("sms_phone".$sms_phone_cnt);
					
					# убираем все кроме цифр из номера
					$new_sms_phone =~ s/[^0-9]//g;
					
					# если после удаления невалидных символов номер не пуст и не уже внесен в БД то проверяем его наличие в белом списке
					if ($new_sms_phone ne "" and $duplicate_check{$new_sms_phone} != 1)
					  {
						# дальнейшие действия только если api ключ верный
						if ($apikey_valid == 1)
						  {
							# проверяем наличие номера в белом списке
							
							# читаем стоимость отправки смс на новый номер (ключ ранее уже прочли)
							my (undef, $this_error) = &smspilot_api($api_key, "checkprice", $new_sms_phone);
							
							if ($this_error eq "")
							  {
								# сохраняем номер если проверка прошла успешно								
								eval {$dbh->do("INSERT OR REPLACE INTO notifications (optname, optvalue) VALUES (?, ?)", undef, "sms_phone".$sms_phone_cnt, $new_sms_phone);};
							  }
							else
							  {
								# записываем факт ошибки в массив
								$phone_errors[$sms_phone_cnt] = 1;
								
								# выводим ошибку
								$err_message = $err_message."<p class='errtext'><strong>SMS номер ".$sms_phone_cnt.":</strong> ".$this_error."</p>";
							  }
						  }
						else
						  {
							# записываем факт ошибки в массив
							$phone_errors[$sms_phone_cnt] = 1;
							
							# выводим ошибку
							$err_message = $err_message."<p class='errtext'><strong>SMS номер ".$sms_phone_cnt.":</strong> сохранение невозможно, т.к. не удалось проверить возможность отправки SMS на этот номер.</p>";  
						  }
					  }
				  }
				else # номер пуст 
				  {
					# удаляем номер телефона из БД					
					eval {$dbh->do("DELETE FROM notifications WHERE optname = ?", undef, "sms_phone".$sms_phone_cnt);};
				  }
			
				$sms_phone_cnt += 1;
			  }
			  
			  
			# устанавливаем галочки на отправку смс
			
			# заново устанавливаем счетчик телефонных номеров
			$sms_phone_cnt = 1;
			  
			# после сохранения номеров в БД, читаем номера из БД и если номер есть (т.е. проверен то ставим галочку)
			while ($sms_phone_cnt <= 2)
			  {
				my $this_phone = &read_notifications_option("sms_phone".$sms_phone_cnt);
				
				# устанавливаем галочку если проверка прошла успешно
				if ($this_phone =~/^[0-9]+$/ and $query->param("sms_phone".$sms_phone_cnt."_enabled") eq "yes")
				  {					
					eval {$dbh->do("INSERT OR REPLACE INTO notifications (optname, optvalue) VALUES (?, 'yes')", undef, "sms_phone".$sms_phone_cnt."_enabled");};
				  }
				
				$sms_phone_cnt += 1;
			  }
		  }


		# выводим сохраненные номера и состояние галочек
		
		# по умолчанию опция уведомления выключена
		local  $sms_phone1_enabled = "";
		local  $sms_phone2_enabled = "";

		# устанавливаем галочку если уведомления включены
		if (&read_notifications_option("sms_phone1_enabled") eq "yes")
		  {
			$sms_phone1_enabled  = "checked";
		  }

		# устанавливаем галочку если уведомления включены
		if (&read_notifications_option("sms_phone2_enabled") eq "yes")
		  {
			$sms_phone2_enabled  = "checked";
		  }

		# читаем номер телефона 1
		local $sms_phone1 = &read_notifications_option("sms_phone1");
		local $sms_phone2 = &read_notifications_option("sms_phone2");
		
		# однократно показываем неправильное значение
		if ($query->param("sms_phone1") ne "" and $phone_errors[1] == 1)
		  {
			$sms_phone1 = $query->param("sms_phone1");
			$sms_phone1 =~ s/[^0-9]//g;
		  }
		
		if ($query->param("sms_phone2") ne "" and $phone_errors[2] == 1)
		  {
			$sms_phone2 = $query->param("sms_phone2");
			$sms_phone2 =~ s/[^0-9]//g;
		  }
		
		# если хотя бы одна ошибка выводим сообщение о возврате к предыдущим значениям 
		if ($phone_errors[1] == 1 or $phone_errors[2] == 1)
		  {
			$err_message = $err_message."<p class='errtext'><img src='/i/error.svg' width='12' height='12'>&nbsp;&nbsp;<strong>возвращены </strong> <a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=smsnotify&rnd=$rnd#result'>предыдущие настройки</a></p>";
		  }

		# если номер(а) не пуст(ы) и нет ошибок то читаем стоимость отправки смс на номер 1 и номер 2
		if ($disable_controls eq "")
		  {
			# номер 1
			if ($sms_phone1 ne "" and $phone_errors[1] != 1)
			  {
				# читаем стоимость отправки смс на новый номер
				my ($sms_phone_cost, $sms_phone_error) = &smspilot_api($api_key, "checkprice", $sms_phone1);

				if ($sms_phone_cost ne "" and $sms_phone_error eq "")
				  {
					$phone1_smsprice = "<small><img src='/i/info.svg' style='vertical-align:middle' height='14' width='14'> <a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=smsnotify&subaction=sendtestsms&number=1&balance=".uri_escape($this_balance)."&rnd=$rnd#result' onclick=".'"'."if(confirm('ОТПРАВИТЬ ТЕСТОВОЕ SMS?\\n\\nНомер:  $sms_phone1\\nСтоимость: $sms_phone_cost руб.')){$pageloader_js;}else{return false;}".'"'.">отправка 1 SMS на данный номер</a> стоит <strong>$sms_phone_cost руб.</strong></small><br>";
				  }
			  }

			# номер 2
			if ($sms_phone2 ne "" and $phone_errors[2] != 1)
			  {
				# читаем стоимость отправки смс на новый номер
				my ($sms_phone_cost, $sms_phone_error) = &smspilot_api($api_key, "checkprice", $sms_phone2);

				if ($sms_phone_cost ne "" and $sms_phone_error eq "")
				  {
					$phone2_smsprice = "<small><img src='/i/info.svg' style='vertical-align:middle' height='14' width='14'> <a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=smsnotify&subaction=sendtestsms&number=2&balance=".uri_escape($this_balance)."&rnd=$rnd#result' onclick=".'"'."if(confirm('ОТПРАВИТЬ ТЕСТОВОЕ SMS?\\n\\nНомер:  $sms_phone2\\nСтоимость: $sms_phone_cost руб.')){$pageloader_js;}else{return false;}".'"'.">отправка 1 SMS на данный номер</a> стоит <strong>$sms_phone_cost руб.</strong></small><br>";
				  }
			  }
		  }
		
		# выводим страницу настроек отправки СМС
		$action_output = join("",&ssi_include($page_templates_dir."settings_smsnotify_config.html"));
	  }
	else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
elsif ($this_todo eq "ntfy") ###### взаимодействие через NTFY-сервер ######
  {
    # проверяем права пользователя
    if ($permissions_level == 2)
      {
		# если надо вывести справку по командам для текущего регулятора
		if ($this_subaction eq "cmdreference") 
		  {
			# инициализируем переменную содержащую html справки по всем командам бота
			local $commands_reference = "";
			
			# получаем cgi имя файлов регулятора
			$regulator_cgi_filename = &read_regulator_option("cgifilename");
			
			# если регулятор выбран, то подключаем описание специфичных команд бота для текущего регулятора
			if ($regulator_cgi_filename ne "") 
			  {
				# подключаем общие функции регулятора
				my $common_subs_fname = $regulator_cgi_filename."_common_subs";
				eval `$getcode_executable \./regulator/$common_subs_fname $checks_passed 2>/dev/null`; 
				if ($@) {warn $@;} # если ошибка то пишем в лог
			  }					

			# далее выводим справку по командам из хэша
			foreach my $botcmd_pos (sort { $a <=> $b } keys %bot_commands_help_cmdname)
				{
				  # читаем справочный текст по командам из соответствующих хэшей
				  my $bot_cmd_name = $bot_commands_help_cmdname{$botcmd_pos};
				  my $bot_cmd_desc = $bot_commands_help_cmddesc{$botcmd_pos};
				  
				  # преобразуем \n \x{0a} в <br>
				  $bot_cmd_name =~s /\n/<br>/g;
				  $bot_cmd_desc =~s /\n/<br>/g;
				  
				  # добавляем справку по команде
				  $commands_reference = $commands_reference."<p><small><strong>$bot_cmd_name</strong><br>$bot_cmd_desc</small></p>";
				}
			
			# выводим html справки по командам бота
			$action_output = join("",&ssi_include($page_templates_dir."settings_ntfy_cmd.html"));
		  }
		else
		  {
			# получаем интервал запуска скрипта webcontrol через cron 
			local $webcontrol_cron_interval_in_minutes = &get_webcontrol_cron_time_period_minutes;
			
			# инициализируем сообщение диагностики
			local $save_diagnostics = "";

			# кнопка включения / выключения взаимодействия через NTFY + диагностика
			local $ntfy_diagnostics = "<p>взаимодействие выключено</p>";
			
			# действие - включение взаимодействия
			if ($this_subaction eq "enablentfy" and &read_notifications_option("ntfy_interaction_enabled") ne "yes")
			  {
				# текст тестового уведомления
				my $test_message = "Проверка отправки уведомлений.";
				
				# пытаемся отправить уведомление (все проверки параметров происходят внутри ф-ции отправки)
				my $sent_msgid = &ntfy_send($test_message,&read_notifications_option("ntfy_email"));
				
				# если отправка успешна - то получаем идентификатор сообщения
				if ($sent_msgid ne "")
				  {
					# задержка после отправки
					sleep(1);
					
					# пытаемся прочитать только что размещенное сообщение
					my $read_msg = &ntfy_readmsg($sent_msgid);
					
					# если прочитаное сообщение совпадает с отправленным
					if ($read_msg eq $test_message)
					  {
						eval {$dbh->do("INSERT OR REPLACE INTO notifications (optname,optvalue) VALUES ('ntfy_interaction_enabled','yes')");};
					  }
					else
					  {
						$ntfy_diagnostics = "<p class='errtext'><strong>ошибка проверки уведомления</strong></p>";
					  }
				  }
				else
				  {
					$ntfy_diagnostics = "<p class='errtext'><strong>ошибка отправки уведомления</strong></p>";
				  }
				
			  }
			
			# действие - выключение взаимодействия
			if ($this_subaction eq "disablentfy")
			  {
				eval {$dbh->do("DELETE FROM notifications WHERE optname = 'ntfy_interaction_enabled'");};
			  }
			
			# действие - сохранение настроек (только если взаимодействие выключено)
			if ($this_subaction eq "saveparams" and &read_notifications_option("ntfy_interaction_enabled") ne "yes")
			  {
				# присваиваем входные парметры
				my $ntfy_url   = $query->param('ntfy_url');
				my $ntfy_user  = $query->param('ntfy_user');
				my $ntfy_pwd   = $query->param('ntfy_pwd');
				my $ntfy_email = $query->param('ntfy_email');
				my $ntfy_priority = $query->param('ntfy_priority');
				
				# очищаем входные парметры от нежелательных символов
				$ntfy_url   =~ s/[$"' ]+//g;
				$ntfy_user  =~ s/[$"' ]+//g; 
				$ntfy_email =~ s/[$"' ]+//g;
				
				$ntfy_pwd   =~ s/["' ]+//g;
							
				# ограничиваем длину полей
				$ntfy_url   = substr($ntfy_url,0,600);
				$ntfy_user  = substr($ntfy_user,0,200);
				$ntfy_pwd   = substr($ntfy_pwd,0,200);
				$ntfy_email = substr($ntfy_email,0,200);
				
				# отдельно проверяется каждый параметр

				## полный URL уведомлений
				if ($ntfy_url eq "")
				  {
					# если URL пуст то удаляем
					eval {$dbh->do("DELETE FROM notifications WHERE optname = 'ntfy_url'");};
					
					# и снимаем галочку "обработка команд"
					eval {$dbh->do("DELETE FROM notifications WHERE optname = 'ntfy_execute_commands'");};
				  }
				elsif ($ntfy_url =~/^http(s)?:\/\/([\w-]+\.)+[\w]+\/([\w-]*)$/i) # если URL правильный
				  {
					# сохраняем URL в БД
					$dbh->do("INSERT OR REPLACE INTO notifications (optname,optvalue) VALUES ('ntfy_url',?)", undef, $ntfy_url) or $save_diagnostics = "<p class='errtext'>ошибка записи URL темы уведомлений</p>";
				  }
				else
				  {
					$save_diagnostics = "<p class='errtext'>неверный URL темы уведомлений</p>";
				  }
				
				## установка галочки "обработка команд" только если URL правильный
				if ($query->param('ntfy_execute_commands') eq "yes")
				  {
					if (&read_notifications_option("ntfy_url") ne "")
					  {
						# сохраняем URL в БД
						$dbh->do("INSERT OR REPLACE INTO notifications (optname,optvalue) VALUES ('ntfy_execute_commands','yes')") or $save_diagnostics = $save_diagnostics."<p class='errtext'>ошибка записи опции выполнения команд</p>";
					  }
				  }
				else
				  {
					# снимаем галочку "обработка команд"
					eval {$dbh->do("DELETE FROM notifications WHERE optname = 'ntfy_execute_commands'");};
				  }
				
				
				## имя пользователя
				if ($ntfy_user eq "")
				  {
					# очищаем имя пользователя
					eval {$dbh->do("DELETE FROM notifications WHERE optname = 'ntfy_user'");};
					
					# снимаем галочку "авторизация"
					eval {$dbh->do("DELETE FROM notifications WHERE optname = 'ntfy_require_auth'");};
				  }
				elsif ($ntfy_user =~ /[^\-a-zA-Z0-9.]+/) # неверное имя пользователя
				  {
					$save_diagnostics = $save_diagnostics."<p class='errtext'>недопустимые символы в имени пользователя - используйте <strong>цифры, латинские буквы и . -</strong></p>";
				  }
				else # верное имя пользователя
				  {
					$dbh->do("INSERT OR REPLACE INTO notifications (optname,optvalue) VALUES ('ntfy_user',?)", undef, $ntfy_user) or $save_diagnostics = $save_diagnostics."<p class='errtext'>ошибка записи имени пользователя</p>";
				  }
				
				
				## пароль			
				if ($ntfy_pwd eq "")
				  {
					# очищаем пароль
					eval {$dbh->do("DELETE FROM notifications WHERE optname = 'ntfy_pwd'");};
					
					# снимаем галочку "авторизация"
					eval {$dbh->do("DELETE FROM notifications WHERE optname = 'ntfy_require_auth'");};
				  }
				elsif ($ntfy_pwd =~ /[^a-zA-Z0-9!@#%&*()_=+:;\$\^\-]+/) # неверный пароль 
				  {
					$save_diagnostics = $save_diagnostics."<p class='errtext'>недопустимые символы в пароле пользователя - используйте <strong>цифры, латинские буквы и ! \@ # \$ % ^ & * ( ) - _ = + : ; </strong></p>";
				  }
				else # верное 
				  {
					$dbh->do("INSERT OR REPLACE INTO notifications (optname,optvalue) VALUES ('ntfy_pwd',?)", undef, $ntfy_pwd) or $save_diagnostics = $save_diagnostics."<p class='errtext'>ошибка записи пароля пользователя</p>";
				  }
		
				
				## галочка авторизации
				if ($query->param('ntfy_require_auth') eq "yes")
				  {
					if (&read_notifications_option("ntfy_user") ne "" and &read_notifications_option("ntfy_pwd") ne "")
					  {
						# сохраняем URL в БД
						$dbh->do("INSERT OR REPLACE INTO notifications (optname,optvalue) VALUES ('ntfy_require_auth','yes')") or $save_diagnostics = $save_diagnostics."<p class='errtext'>ошибка записи опции включения авторизации</p>";
					  }
				  }
				else
				  {
					# снимаем галочку "требуется авторизация"
					eval {$dbh->do("DELETE FROM notifications WHERE optname = 'ntfy_require_auth'");};
				  }			
				
				
				## галочка форматирования
				if ($query->param('ntfy_format_text') eq "yes")
				  {
					# сохраняем в БД
					$dbh->do("INSERT OR REPLACE INTO notifications (optname,optvalue) VALUES ('ntfy_format_text','yes')") or $save_diagnostics = $save_diagnostics."<p class='errtext'>ошибка записи опции включения форматирования</p>";
				  }
				else
				  {
					# снимаем галочку "требуется авторизация"
					eval {$dbh->do("DELETE FROM notifications WHERE optname = 'ntfy_format_text'");};
				  }		
			
				
				## сохранение e-mail
				if ($ntfy_email eq "")
				  {
					# очищаем имя пользователя
					eval {$dbh->do("DELETE FROM notifications WHERE optname = 'ntfy_email'");};
				  }
				elsif ($ntfy_email =~ /^[a-z0-9._+-]+@[a-z0-9.-]+\.[a-z]{2,63}$/i) # верный e-mail
				  {
					$dbh->do("INSERT OR REPLACE INTO notifications (optname,optvalue) VALUES ('ntfy_email',?)", undef, $ntfy_email) or $save_diagnostics = $save_diagnostics."<p class='errtext'>ошибка записи e-mail</p>";
				  }
				else # неверный e-mail
				  {
					$save_diagnostics = $save_diagnostics."<p class='errtext'>недопустимый формат адреса e-mail</p>";
				  }
				
				
				## сохранение приоритета
				if ($ntfy_priority =~/^(3|4|5)$/)
				  {
					$dbh->do("INSERT OR REPLACE INTO notifications (optname,optvalue) VALUES ('ntfy_priority',?)", undef, ($ntfy_priority*1)) or $save_diagnostics = $save_diagnostics."<p class='errtext'>Ошибка записи приоритета уведомлений</p>";
				  }

			
				## если ошибок нет и хотя бы одно поле не пустое 
				if ($save_diagnostics eq "" and ($ntfy_url ne "" or $ntfy_user ne "" or $ntfy_pwd ne "" or $ntfy_email ne ""))
				  {
					$save_diagnostics = "<p class='oktext'>Настройки успешно сохранены</p>";
				  }
			  }
		
			
			## просмотр ##
			
			# по умолчанию настройки NTFY активны
			local $controls_disabled = "";

			# не выводим html на отправку тестового уведомления
			local $send_test_message_link = "";

			# диагностика отправки тестового сообщения
			local $send_test_message_diag = "";
			
			# html код кнопки по умолчанию
			my $button_html = "<p><input class='button' type='submit' value='включить взаимодействие'></p><input type='hidden' name='subaction' value='enablentfy'>";

			# читаем из БД настройку включения взаимодействия через NTFY
			my $this_ntfy_interaction_enabled = &read_notifications_option("ntfy_interaction_enabled");
			
			# если взаимодействие включено
			if ($this_ntfy_interaction_enabled eq "yes")
			  {
				# выводим кнопку выключения взаимодействия
				$button_html = "<p><input class='button button-outline' type='submit' value='отключить взаимодействие'></p><input type='hidden' name='subaction' value='disablentfy'>";
			  
				$ntfy_diagnostics = "<p class='oktext'><strong>взаимодействие включено</strong></p>";
				
				# выключаем элементы управления
				$controls_disabled = "disabled";

				# если происходит отправка тестого сообщения
				if ($this_subaction eq "sendtestmsg")
				  {
					# пытаемся отправить уведомление (все проверки параметров происходят внутри ф-ции отправки)
					my $test_msgid = &ntfy_send("Это тестовое уведомление.",&read_notifications_option("ntfy_email"));
					
					# если уведомлеение успешно отправлено
					if ($test_msgid ne "")
					  {
						$send_test_message_diag = "<span class='oktext'>успешно отправлено</span>";
					  }
					else
					  {
						$send_test_message_diag = "<span class='errtext'>ошибка отправки</span>";
					  }
				  }
				
				# выводим html на отправку тестового уведомления
				$send_test_message_link = join("",&ssi_include($page_templates_dir."settings_ntfy_testmsg.html"));
			  }

			# добавляем диагностику или ошибки выше кнопки
			$ntfy_diagnostics = $ntfy_diagnostics.$button_html;
			
			# читаем значения настроек NTFY
			local $ntfy_url   = &read_notifications_option("ntfy_url");
			local $ntfy_user  = &read_notifications_option("ntfy_user");
			local $ntfy_pwd   = &read_notifications_option("ntfy_pwd");
			local $ntfy_email = &read_notifications_option("ntfy_email");
					
			# частичная защита от повреждения html интерфейса
			# убираем пробелы кавычки и потенциально опасные символы ($)
			$ntfy_url   =~ s/[$"' ]+//g;
			$ntfy_user  =~ s/[$"' ]+//g; 
			$ntfy_email =~ s/[$"' ]+//g;
			
			# заменяем @ на ее код 
			$ntfy_email =~ s/\@/&#64;/g;
			
			# заменяем в пароле символы из списка на их шестнадцетиричное представление

			# Список символов, которые нужно заменить
			my $chars = '!@#$%^&*()-_=+:;';		

			# Экранируем спецсимволы для использования в регулярном выражении
			my $pattern = quotemeta($chars);		
			
			# сама замена
			$ntfy_pwd  =~ s/([$pattern])/'&#' . ord($1) . ';'/ge;		
			
			# инициализируем отображение галочек
			local $ntfy_execute_commands = "";
			local $ntfy_require_auth_enabled = "";
			local $ntfy_format_text = "";
			
			local $telegram_warning = "";
			
			# ставим галочку если включно выполнение команд
			if (&read_notifications_option("ntfy_execute_commands") eq "yes")
			  {
				$ntfy_execute_commands  = "checked";
				
				# если включено взаимодействие через Telegram, то выводим предупреждение о том, что команды не будут выполнятся
				if (&read_notifications_option("notifications_enabled") eq "yes" and $this_ntfy_interaction_enabled eq "yes")
				  {
					$telegram_warning = "<p class='errtext'><small><img src='/i/infoor.svg' style='vertical-align:middle' height='14' width='14'>&nbsp;<strong>поскольку включена обработка управляющих команд через NTFY-сервис, обработка команд через <a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=notifications&rnd=$rnd'>Telegram</a> производится не будет</strong></small></p>";
				  }
				
			  }
			
			# ставим галочку если требуется авторизация
			if (&read_notifications_option("ntfy_require_auth") eq "yes")
			  {
				$ntfy_require_auth_enabled = "checked";
			  }
				
			# ставим галочку если включено форматирование
			if (&read_notifications_option("ntfy_format_text") eq "yes")
			  {
				$ntfy_format_text = "checked";
			  }
			
			# формируем выпадающий список приоритета
			local $priority_options_html = &generate_ntfy_priority_selection_html(&read_notifications_option("ntfy_priority"));		
			
			# выводим страницу настройки NTFY взаимодействия
			$action_output = join("",&ssi_include($page_templates_dir."settings_ntfy.html"));
		  }	
	  }
	else # нет прав на выполнение
	  {
        $action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
  }
else ###### действие не выбрано - выводим меню настроек ######
  {
	$action_output = join("",&ssi_include($page_templates_dir."settings_page_menu.html"));
  }

# если мы в ознакомительном режиме то выводим соответствующее сообщение
if ($eval_limitation == 1)
  {
	# если присутствует сохраненный лицензионный ключ
	if (glob($webcontrol_dir."lic/*.lic"))
	  {
		$evaluation_banner = $evaluation_banner_licanse_error;
	  }
	
	$action_output = $evaluation_banner.$action_output;
  }

# показываем страницу настроек               
&show_page($page_templates_dir."page_template.html", $cookie_text);
 
# ================== тут кончается сказка и начинается чистая правда (sub begin) ====================

# функция формирует HTML строки таблицы с данными о пользователях системы
# в случае ошибки возвращает пусто

sub generate_users_list{

my $strings_html="";
my $this_sql_error=0;

my $sth = $dbh->prepare("SELECT userid, username, permissions FROM users ORDER BY username") or $this_sql_error=1;
$sth->execute() or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    while(my @row = $sth->fetchrow_array())
	    {
			# получаем данные о пользователе из БД
			local $this_userid =$row[0];
			local $this_username = $row[1];
			local $this_permissions_level_name = $access_level_name{$row[2]}; 

			# добавляем строку в таблицу       
			$strings_html=$strings_html.join("",&ssi_include($page_templates_dir."settings_manage_users_string.html"));
        }
    
	$sth->finish();
  }

return $strings_html;

}
 
# --------------------------------------------------------------------------------

# функция создает html код списка уровней доступа пользователя
# получает текущий уровень доступа и выбирает его по умолчанию  

sub generate_user_permissions_selection_html {

# чтение входных параметров
my $current_user_permission_level = @_[0];

my $selection_html = "<label>Сменить тип пользователя</label>\n<select name='user_permissions_level'>\n";

# цикл по всем кодам разрешения, очередность которых содержится в массиве
foreach my $perm_level_code (sort keys %access_level_name)
       {
		my $selected = ""; 
        my $selected_sign = ""; 
		
        # если код разрешения совпадает с текущим
        if ($perm_level_code eq $current_user_permission_level)
          {
            $selected = " selected";
            $selected_sign = " - текущий";
		  }

		# добавляем строку в выпадающий список
        $selection_html = $selection_html."<option value='".$perm_level_code."'".$selected.">".$access_level_name{$perm_level_code}.$selected_sign."</option>\n"; 
       }

return $selection_html."</select>";

}

# --------------------------------------------------------------------------------

# функция создает html страницы редактирования пользователя
# получает ВАЛИДНЫЙ id пользователя  

sub generate_user_edit_page_html {

# чтение входных параметров
local $this_edituser_id = @_[0]*1;

my $edit_user_html = "";

# получаем имя пользователя и код уровня доступа (0 и 3 элемент массива возвр. процедурой чтения из ДБ)
local ($edituser_name,$edituser_pwd,undef,$edituser_accesslevel,$edituser_tag) = &get_userdetails_by_userid($this_edituser_id); 

# инициализируем переменные
local $password_recover_key_html = "";
local $permissions_seletion_html = "";
local $delete_button = "";

local $confvalue = hmac_md5_hex($CUID.$edituser_name);

# нельзя сменить уровень доступа для себя и системного пользователя, для остальных - можно
if ($edituser_name ne $default_user and $this_edituser_id != $CUID)
  {
	
	# список для смены уровня доступа
	$permissions_seletion_html = &generate_user_permissions_selection_html($edituser_accesslevel);	

	# кнопка удаления			    
	$delete_button = "<br><a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=users&deleteuser=".$this_edituser_id."&confdelete=".$confvalue."&rnd=$rnd#userlist' class='errtext' onclick=".'"'."if(confirm('Удалить пользователя?')){return true;}else{return false;}".'"'.">удалить</a>";
  }

# показываем ключ восстановления для системного пользователя и выводим состояние опции ручного восстановления пароля 
if ($edituser_name eq $default_user)
  {
	local $hardware_pwd_recovery_enabled = "";

	# проверяем включена ли процедура физического восстановления пароля
	if (&read_notifications_option("hardware_pwd_recovery_enabled") eq "yes")
	  {
		$hardware_pwd_recovery_enabled = " checked";
	  }
	
	# генерируем ключ для восстановления пароля
	local $password_recover_key = uc(hmac_md5_hex($edituser_tag.$edituser_pwd));
	
	# html восстановления пароля
	$password_recover_key_html =  join("",&ssi_include($page_templates_dir."settings_manage_users_edit_user_recovery_key.html"));
  }

# формируем страницу редактирования пользователя
$edit_user_html = join("",&ssi_include($page_templates_dir."settings_manage_users_edit_user.html")); 

return $edit_user_html;

}

# --------------------------------------------------------------------------------

# функция возвращает количество пользовательских параметров = строк в таблице userparams 
# если ошибка - возвращает пусто.

sub get_number_of_userparams{

my $this_sql_error = 0;
my $user_params_cnt = "";

my $sth = $dbh->prepare("SELECT COUNT(*) FROM userparams") or $this_sql_error=1;
$sth->execute() or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
    $user_params_cnt = $row[0];
    $sth->finish();
  }

return $user_params_cnt;

}

# --------------------------------------------------------------------------------

# функция формирует HTML строк таблицы с данными о пользовательских параметрах
# получает circuitname регулятора и теплогенератора
# в случае ошибки возвращает пусто

sub generate_userparams_list{

use Encode;

# читаем circuitname регулятора и теплогенератора 

# чтение входных параметров
my $regulator_circuitname = @_[0];
my $heater_circuitname = 	@_[1];
 
my $strings_html = "";
my $this_sql_error = 0;

my $sth = $dbh->prepare("SELECT paramid, position, paramname, circuitname, translation FROM userparams ORDER BY position") or $this_sql_error=1;
$sth->execute() or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    while(my @row = $sth->fetchrow_array())
	    {
			# получаем данные из БД
			local $this_paramid =$row[0];
			local $this_position = $row[1];
			local $this_paramname = $row[2];
			   my $this_circuitname = $row[3];
			local $this_translation = $row[4];

			# если наименование параметра не задано то пытаемся получить его из хеша перевода параметров 
			if ($this_translation eq "")
			  {
				$this_translation = $param_translation{$this_paramname};
			  }
			else
			  {
				# перекодируем из кодировки (UTF-8) в кодировку 1251   
				$this_translation = encode('Windows-1251', $this_translation);
			  }


			# если наименование параметра не задано то пытаемся получить его из хеша перевода параметров 
			if ($this_translation eq "")
			  {
				$this_translation = "задайте наименование параметра";
			  }

			# добавляем к параметру имя устройства
			if ($this_circuitname eq $regulator_circuitname)
			  {
				$this_paramname = "<strong>".$this_paramname."</strong><br><small>(регулятор)</small>";
			  }
			elsif ($this_circuitname eq $heater_circuitname)
			  {
				$this_paramname = "<strong>".$this_paramname."</strong><br><small>(теплогенератор)</small>";
			  }
			
			# добавляем строку в таблицу       
			$strings_html=$strings_html.join("",&ssi_include($page_templates_dir."settings_userparams_string.html"));
		  
		}
    
	$sth->finish();
  }

return $strings_html;

}
 
# --------------------------------------------------------------------------------

# функция проверяет есть ли параметр с таким id 
# возвращает 1 если есть или 0 если нет 
# если ошибка - возвращает пусто.

sub check_userparam_present{

my $paramid = @_[0];

my $this_sql_error = 0;
my $param_present = "";

my $sth = $dbh->prepare("SELECT COUNT(paramid) FROM userparams WHERE paramid=?1") or $this_sql_error=1;
$sth->execute($paramid) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
    $param_present = $row[0];
    $sth->finish();
  }

return $param_present;

}

# --------------------------------------------------------------------------------

# функция формирует HTML для редактирования параметра из строки таблицы пользовательских параметрах
# получает circuitname регулятора и теплогенератора
# получает id праметра
# в случае ошибки возвращает html с плейсхолдерами

sub edit_userparam{

use Encode;

# читаем circuitname регулятора и теплогенератора 

# чтение входных параметров
my $regulator_circuitname = @_[0];
my $heater_circuitname = 	@_[1];
my $userparamid        = 	@_[2]; 
 
my $result_html = "";
my $this_sql_error = 0;

my $sth = $dbh->prepare("SELECT paramid, position, paramname, circuitname, translation FROM userparams WHERE paramid = ?1") or $this_sql_error=1;
$sth->execute($userparamid) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
	my @row = $sth->fetchrow_array();
	    
	# получаем данные из БД
	local $this_paramid =$row[0];
	local $this_position = $row[1];
	local $this_paramname = $row[2];
	   my $this_circuitname = $row[3];
	local $this_translation = $row[4];

	# если наименование параметра не задано то пытаемся получить его из хеша перевода параметров 
	if ($this_translation eq "")
	  {
		$this_translation = $param_translation{$this_paramname};
	  }
    else
      {
		# перекодируем из кодировки (UTF-8) в кодировку 1251   
		$this_translation = encode('Windows-1251', $this_translation);
	  }

	# получаем комментарий для параметра
	my @param_details = split(/,/,(&return_empty_on_error(&ebusctl("find -f -e -c $this_circuitname ".$this_paramname))));

	# извлекаем комментарий и тип параметра
	my $ebusd_comment = $param_details[3];
							
	# если перевод праметра не задан то выводим комментарий ebusd	
	local $this_comment = "";

	if ($ebusd_comment ne "")
	  {
		# заменяем символы, которые могут повредить вывод
		$ebusd_comment =~ s/</&lt;/g;
		$ebusd_comment =~ s/>/&gt;/g;

		$this_comment = "<p><small>".$ebusd_comment."</small></p>";
	  }


	# добавляем к параметру имя устройства
	if ($this_circuitname eq $regulator_circuitname)
	  {
		$this_paramname = "<strong>".$this_paramname."</strong><br><small>(регулятор)</small>";
	  }
	elsif ($this_circuitname eq $heater_circuitname)
	  {
		$this_paramname = "<strong>".$this_paramname."</strong><br><small>(теплогенератор)</small>";
	  }

	# добавляем строку редактирования в таблицу       
	$result_html = join("",&ssi_include($page_templates_dir."settings_userparams_editparam.html"));
    
	$sth->finish();
  }

return $result_html;

}
 
# --------------------------------------------------------------------------------

# функция возвращет позицию параметра на странице
# получает id параметра, возвращает позицию 
# если нет такого параметра или ошибка - возвращает пусто.

sub get_userparam_position {

my $paramid = @_[0];

my $this_sql_error = 0;
my $param_position = "";

my $sth = $dbh->prepare("SELECT position FROM userparams WHERE paramid=?1") or $this_sql_error=1;
$sth->execute($paramid) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
    $param_position = $row[0];
    $sth->finish();
  }

return $param_position;

}

# --------------------------------------------------------------------------------

# функция возвращает количество добавленных пользователей Telegram 
# если ошибка - возвращает пусто.

sub get_number_of_telegram_users{

my $this_sql_error = 0;
my $users_cnt = "";

my $sth = $dbh->prepare("SELECT COUNT(*) FROM telegramusers") or $this_sql_error=1;
$sth->execute() or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
    $users_cnt = $row[0];
    $sth->finish();
  }

return $users_cnt;

}

# --------------------------------------------------------------------------------

# функция возвращает html со списком Telegram пользователей, ничего не получает
# внутри себя меняет глобальную переменную $telegram_users_cnt с количеством telegram пользователей 

sub generate_telegram_users_list {

use Encode;

# инициализируем параметры
my $strings_html = "";
my $this_sql_error = 0;

my $sth = $dbh->prepare("SELECT tlgid, tlgnickname, notifyuser, usercancontrol FROM telegramusers ORDER BY tlgid") or $this_sql_error=1;
$sth->execute() or $this_sql_error=1;

if ($this_sql_error == 0)
  {
	# счетчик пользователей
	my $this_users_cnt = 0;
    
	# цикл по пользователям
	while(my @row = $sth->fetchrow_array())
	    {
			# инициализируем переменные
			my $this_notification_html = "";
			my $this_cancontrol_html = "";
			my $dash_sign = "";
			
			
			# получаем данные из БД и перекодируем из кодировки (UTF-8) в кодировку 1251
			my $this_tlgid = encode('Windows-1251', $row[0]);
			my $this_tlgname = encode('Windows-1251', $row[1]);
		    my $this_notification = $row[2];
		    my $this_usercancontrol = $row[3];

            # убираем символы которые могут повредить вывод html
 			$this_tlgname = &do_not_allow_html_output($this_tlgname);
			$this_tlgname =~ s/\$//g;

			# проверяем включены ли уведомления 
			if ($this_notification eq "1")
			  {
				$this_notification_html = "<img src='/i/notification.svg' height='16' width='16' style='vertical-align:middle'> <small>ВКЛ.</small>";
			    $dash_sign = " - ";
			  }
		
			# проверяем разрешено ли пользователю управлять системой через telegram 
			if ($this_usercancontrol eq "1")
			  {
				# добавляем пробел между иконками состояния
				my $space_separator = "";
				if ($this_notification eq "1") {$space_separator = " &nbsp; ";}
				
				$this_cancontrol_html = $space_separator."<img src='/i/rc.svg' height='16' width='16' style='vertical-align:middle'> <small>ВКЛ.</small>";
			    $dash_sign = " - ";
			  }
			
						
			# ссылка на редактирование телеграм пользователя
			my $this_user_string = "<a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=notifications&subaction=edituser&userid=$this_tlgid&rnd=$rnd'>";

			
			# проверяем есть ли имя пользователя
			if ($this_tlgname ne "")
			  {
				$this_user_string = $this_user_string."\@".$this_tlgname."</a>".$dash_sign.$this_notification_html.$this_cancontrol_html;
			  }
			else
			  {
				$this_user_string = $this_user_string."\@".$this_tlgid."</a>".$dash_sign.$this_notification_html.$this_cancontrol_html;
			  }			

			# добавляем строку
			$strings_html = $strings_html."\n<p style='margin-bottom:0.8rem; margin-top:0.8rem;'>".$this_user_string."</p>";

			
			# увеличиваем счетчик
			$this_users_cnt += 1;

		}
	# выставляем глобальнуб переменую - счетчик пользователей тлг
	$telegram_users_cnt = $this_users_cnt;

	$sth->finish();
  }
  
return $strings_html;

}

# --------------------------------------------------------------------------------

# функция проверяет наличие в БД пользователя с таким Telegram id
# получает Telegram id (chat id)
# если есть возвращает 1, если нет то 0, если ошибка - возвращает пусто.

sub check_telegram_user_present{

my $tlgid = @_[0];

my $this_sql_error = 0;
my $cnt = "";

my $sth = $dbh->prepare("SELECT COUNT(tlgid) FROM telegramusers WHERE tlgid = ?1") or $this_sql_error=1;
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

# функция формирует комментарий для параметра системы взятый из файлов конфигурации.
# получает circuitname и название парметра.
# возвращает текст комментария
# если ошибка - возвращает пусто

sub get_ebusd_comments_for_param{

my $circuitname = @_[0];
my $paramname = @_[1];

# получаем все поля описание параметра
my $param_description_string = &return_empty_on_error(&ebusctl("find -f -e -c $circuitname ".$paramname));

# убираем возврат строки
$param_description_string =~ s/\x{0a}//g;

if ($param_description_string eq "")
  {
	return "";
  }

my $comments="";

# в случае если в файле описании попадается контсрукция " , " (т.е. запятая в окружении двойных кавычек) то запятая заменяется на текст  this_is_comma
# т.к. при дальнейшем разбиеннии в массив запятая в кавычках будет воспринята как разделитель
# после разбиения каждое значение проверяется на наличие такого текста и обратно заменяется на запятую
$param_description_string =~ s/,(?!(?:[^"]*"[^"]*")*[^"]*$)/this_is_comma/g;

# получаем комментарий для параметра
my @param_details = split(/,/, $param_description_string);

# проводим обратную операцию по замене this_is_comma на запятую
foreach ( @param_details )
  {  
	$_ =~ s/this_is_comma/,/g;
	$_ =~ s/"+//g;
  }

# т.к. в проекте EBUSD комментарий для разных типов устройств находится в разных местах (и как они додумались!) то читаем все возможные позиции нахождения комментария и если они не пусты - то добавляем текст оттуда.
my @param_position = (19,17,13,11);

# читаем значение текста в этих позициях, ие сли не пусто - то добавляем
foreach my $current_position ( @param_position )
  {

	# извлекаем комментарий 
	my $ebusd_comment = $param_details[$current_position];

	# заменяем символы, которые могут повредить вывод
	$ebusd_comment =~ s/</&lt;/g;
	$ebusd_comment =~ s/>/&gt;/g;
	$ebusd_comment =~ s/\x{0a}//g;

	if ($ebusd_comment ne "")
	  {
		$comments = $comments."<br>".$ebusd_comment;
	  }
  }

return $comments;

}

# --------------------------------------------------------------------------------

# функция проверяет tar.gz архив на возможность разархивирования
# получает путь к файлу.
# если разархивирование происходи без ошибок то возвращает 1, если разархивирование происходит с ошибками или файл отсутствует то возвращает 0 

sub check_tar_gz_archive_extractable{

# получаем путь к файлу архива
my $filepath = @_[0];

if (!-e $filepath)
  {
	return 0;
  }

# The order of redirection is important. For example, the following example redirects only stdout to file. 
# This happens because the stderr is redirected to stdout before the stdout was redirected to file.
# command 2>&1 > file 

# пытаемся провести процедуру разархивирования содержимого архива в dev/null перед этим перенаправляя stderr в stdout
my $errmsg =`sudo tar -zxf $filepath -O 2>&1 > /dev/null`;
				
# если ошибки
if ($? != 0 or $errmsg ne "")
  {
	return 0;
  }

# разархивирование прошло успешно
return 1;

}

# --------------------------------------------------------------------------------

# функция проверяет zip архив на возможность разархивирования
# получает путь к файлу.
# если тест архива происходит без ошибок то возвращает 1, если тест происходит с ошибками или файл отсутствует то возвращает 0 

sub check_zip_archive_extractable{

# получаем путь к файлу архива
my $filepath = @_[0];

if (!-e $filepath)
  {
	return 0;
  }

# тестируем архив
my $errmsg =`sudo unzip -t -qq $filepath 2>&1`;
				
# если ошибки
if ($? != 0 or $errmsg ne "")
  {
	return 0;
  }

# тест прошло успешно
return 1;

}

# --------------------------------------------------------------------------------

# функция возвращает количество пользователей = строк в таблице users 
# если ошибка - возвращает пусто.

sub get_number_of_users{

my $this_sql_error = 0;
my $users_cnt = "";

my $sth = $dbh->prepare("SELECT COUNT(*) FROM users") or $this_sql_error=1;
$sth->execute() or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
    $users_cnt = $row[0];
    $sth->finish();
  }

return $users_cnt;

}

# --------------------------------------------------------------------------------

# функция создает html код списка WiFi сетей
# получает bssid для выделения, возвращает запись "выберите сеть" при ошибке  

sub generate_wifi_networks_selection_options_html {

my $select_bssid = @_[0];

my $selection_html = "";
my $default_selected = " selected";

# читаем список wifi сетей
my @wifi_list = `sudo nmcli -t --colors no --fields IN-USE,BSSID,SSID,SIGNAL,SECURITY device wifi list --rescan yes`;

# убираем символ возврата из каждой строки массива
chomp @wifi_list;

# цикл по всем найденным Wifi сетям 
foreach my $string (@wifi_list)
       {
		# преобразуем строку в кодировку 1251
		$string = encode('Windows-1251', $string);		
		
		# заменяем конструкцию \: на mac_dlmtr
		$string =~ s/\\:/mac_dlmtr/g;
		
		# получаем данные о сети - разделитель значений двоеточие
		my ($in_use, $bssid, $ssid, $signal, $security) = split(/:/, $string);

		# превращаем ssid и bssid в нормальный вид
		$bssid =~ s/mac_dlmtr/:/g;
		$ssid =~ s/mac_dlmtr/:/g;
		
		# убираем символы, которые могут повредить html
		$ssid = &do_not_allow_html_output($ssid);
	
		my $selected = ""; 
		my $selected_sign = ""; 
	
		# проверяем пустое имя SSID, правильность формата mac адреса и поддерживаемый тип безопасности сети (в этом случае добавляем сеть в список)
		if ($ssid ne "" and $bssid =~ /^((?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2})$/ and ($security  =~ /WPA1/ or $security  =~ /WPA2/))
		  {
			# если сеть уже подключена
			if ($in_use eq "*")
			  {
				$selected_sign = " - подключено";
				
				# и при этом не указан BSSID для выделения
				if ($select_bssid eq "")
				  {
					$selected = " selected";
					$default_selected = "";
				  }
			  }

			if ($select_bssid eq $bssid)
			  {
				$selected = " selected";
				$default_selected = "";
			  }

			# добавляем строку в выпадающий список
			$selection_html = $selection_html."<option value='".$bssid."'".$selected.">".$ssid." (сигнал ".$signal."%)".$selected_sign."</option>\n"; 
		  }
	   }

return "<option value=''$default_selected>выберите сеть</option>\n".$selection_html;

}

# --------------------------------------------------------------------------------

# функция проверяет контрольную сумму sha1
# первым параметром получает путь к директории где находится файл с контрольной суммой ("/" на конце обязателен)
# вторым параметром получает имя файла с контрольной суммой (.sha)
# возвращает 1 если контрольная сумма совпала и 0 если не совпала или ошибка

sub check_sha1_hash_using_sha_file {

# получаем путь к файлу .sha и имя файла
my $sha_file_path = @_[0];
my $sha_file_name = @_[1];

# проверяем контрольную сумму
if (-e $sha_file_path.$sha_file_name)
  {
	# проверяем контрольную сумму
	my $hash_check = `cd $sha_file_path && sha1sum -c $sha_file_name 2>&1`;

	# если контрольная сумма правильная
	if ($hash_check =~ /: OK$/)
	  {
		return 1;
	  }
  }

return 0;

}

# --------------------------------------------------------------------------------

# функция проверяет подпись файла по его файлу .sig
# получает путь к файлу .sig
# возвращает 1 если подпись верна или 0 если неверна или ошибка

sub check_signature_using_sig_file {

# получаем путь к файлу .sig
my $sig_file_path = @_[0];

my $trustdb_file_path = $webcontrol_gpg_dir."trustdb.gpg"; 
my $keyring_file_path = $webcontrol_gpg_dir."pubring.kbx";

# проверяем контрольную сумму
my @signature_check = `sudo gpg --trustdb-name $trustdb_file_path --no-default-keyring --keyring $keyring_file_path --verify $sig_file_path 2>&1`;

foreach my $string (@signature_check)
   {
	# если контрольная сумма правильная
	if ($string =~ /^gpg: Good signature from/)
	  {
		return 1;
	  }
   }

return 0;

}

# --------------------------------------------------------------------------------

# функция создает html код списка для выбора значения параметра (для последующей передачи на narodmon)
# получает значение параметра и выбранную позицию параметра (значение позиции параметра 0 или пусто означает что значение выбирается целиком)  

sub generate_narodmon_param_value_position_selection_options {

# чтение входных параметров
my $param_value = @_[0];
my $selected_value_position = @_[1];

# убираем двойные кавычки
$param_value =~ s/"+//g;

# убираем одинарную кавычку
$param_value =~ s/'+//g;	

# убираем знаки <>
$param_value =~ s/<//g;
$param_value =~ s/>//g;

my $selection_html = "";

# создаем массив из значений компонентов параметра (разделение по символу ";")
my @values_array = split(/;/, $param_value);

# получаем размер массива
my $values_array_size = @values_array; 

# если в массиве только один элемент то выбираем позицию 0 (т.е. выбираем все значение целиком) 
if ($values_array_size == 1 or $selected_value_position eq "" or $selected_value_position == 0)
  {
	$option_position_0_selected = " selected";
  } 

# добавляем опцию выбора значения целиком 
$selection_html = '<option value="0"'.$option_position_0_selected.">передать значение как есть</option>\n"; 

# если присутствует несколько компонентов в значении
if ($values_array_size > 1)
  {

	# позиция компонента
	my $position = 1;

	# цикл по всем компонентам в значении
	foreach my $component_value (@values_array)
		   {
			my $selected = ""; 
			 			
			# если код режима совпадает с текущим
			if ($selected_value_position eq $position)
			  {
				$selected = " selected";
			  }

			# добавляем строку в выпадающий список
			$selection_html = $selection_html.'<option value="'.$position.'"'.$selected.">[$position] ".$component_value."</option>\n"; 

			# увеличиваем счетчик
			$position += 1;
		   }
  }

return $selection_html;

}

# --------------------------------------------------------------------------------

# функция создает html списка для выбора метода обработки значения параметра (при передаче на narodmon)
# получает номер функции обработки и выбирает его в выпадающем списке (значение 0 или пусто означает что значение не обрабатывается)  

sub generate_narodmon_param_value_prc_functions_selection_options {

# чтение входных параметров
my $prc_function_number = @_[0];

my $selection_html = "";
my $without_prc_selected = "";

# если значение функции 0 или пусто, то выбираем опцию "без обработки" 
if ($prc_function_number eq "" or $prc_function_number == 0)
  {
	$without_prc_selected = " selected";
  } 

# добавляем опцию "без обработки" 
$selection_html = '<option value="0"'.$without_prc_selected.">без обработки</option>\n"; 

# далее в цикле выводим названия функций обработки
foreach my $prc_func_number (sort { $a <=> $b } keys %narodmon_prc_functions)
	{
		my $selected = ""; 
			 			
		# если код функции совпадает с текущим
		if ($prc_func_number eq $prc_function_number)
		  {
			$selected = " selected";
		  }

		# добавляем строку в выпадающий список
		$selection_html = $selection_html.'<option value="'.$prc_func_number.'"'.$selected.">".$narodmon_prc_functions{$prc_func_number}."</option>\n"; 
	}					

return $selection_html;

}

# --------------------------------------------------------------------------------

# функция проверяет есть ли такое сочетание circutname;paramname в таблице narodmon
# если есть или ошибка возвращает 1, если нет то возвращает 0

sub check_circuitname_paramname_already_added {

my $circuitname = @_[0];
my $paramname = @_[1];

my $this_sql_error = 0;
my $cnt = "";

my $sth = $dbh->prepare("SELECT COUNT(paramid) FROM narodmon WHERE LOWER(circuitname_paramname) = LOWER(?1)") or $this_sql_error=1;
$sth->execute("$circuitname;$paramname") or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
    $cnt = $row[0];
    $sth->finish();

	if ($cnt eq "0")
	  {
		return 0;
	  }
  }

return 1;

}

# --------------------------------------------------------------------------------

# функция проверяет есть ли такое имя датчика в таблице narodmon
# если есть или ошибка возвращает 1, если нет то возвращает 0

sub check_duplicate_sensorname {

my $this_sensorname = @_[0];

my $this_sql_error = 0;
my $cnt = "";

my $sth = $dbh->prepare("SELECT COUNT(paramid) FROM narodmon WHERE LOWER(sensorname) = LOWER(?1)") or $this_sql_error=1;
$sth->execute($this_sensorname) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
    $cnt = $row[0];
    $sth->finish();

	if ($cnt eq "0")
	  {
		return 0;
	  }
  }

return 1;

}

# --------------------------------------------------------------------------------

# функция формирует HTML строк с данными о параметрах передаваемых на narodmon
# получает circuitname регулятора и теплогенератора
# в случае ошибки возвращает пусто

sub generate_narodmon_params_list{

use Encode;

# читаем circuitname регулятора и теплогенератора 

# чтение входных параметров
my $regulator_circuitname = @_[0];
my $heater_circuitname = 	@_[1]; 
 
my $strings_html = "";
my $this_sql_error = 0;

my $sth = $dbh->prepare("SELECT paramid, circuitname_paramname, sensorname, sensorcomment FROM narodmon ORDER BY sensorname") or $this_sql_error = 1;
$sth->execute() or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    while(my @row = $sth->fetchrow_array())
	    {
			# получаем данные из БД
			local $this_paramid = $row[0];
			   my ($this_circuitname, $this_paramname) = split(/;/, $row[1]);
			local $this_sensorname = $row[2];
			local $this_sensorcomment = $row[3];
			
			# пытаемся получить название из хеша перевода параметров 
			local $this_translation = $param_translation{$this_paramname};

			# если перевода нет - выводим название как есть
			if ($this_translation eq "")
			  {
				$this_translation = $this_paramname;
			  }
			  
			# перекодируем комментарии к имени датчика из кодировки (UTF-8) в кодировку 1251   
			$this_sensorcomment = encode('Windows-1251', $this_sensorcomment);

			# добавляем к параметру имя устройства
			if ($this_circuitname eq $regulator_circuitname)
			  {
				$this_translation = "<small>".$this_translation." - регулятор</small>";
			  }
			elsif ($this_circuitname eq $heater_circuitname)
			  {
				$this_translation = "<small>".$this_translation." - теплогенератор</small>";
			  }
			
			# добавляем строку в таблицу       
			$strings_html=$strings_html.join("",&ssi_include($page_templates_dir."settings_narodmon_string.html"));
		  
		}
    
	$sth->finish();
  }

return $strings_html;

}
 
# --------------------------------------------------------------------------------

# функция проверяет наличие в таблице narodmon параметра с таким id
# получает id параметра
# если есть возвращает 1, если нет или ошибка то 0

sub check_narodmon_param_present{

my $paramid = @_[0];

if ($paramid !~/^[0-9]+$/)
  {
	return 0;	
  }

my $this_sql_error = 0;
my $cnt = 0;

my $sth = $dbh->prepare("SELECT COUNT(paramid) FROM narodmon WHERE paramid = ?1") or $this_sql_error=1;
$sth->execute($paramid) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
    $cnt = $row[0];
    $sth->finish();
  }

return $cnt;

}

# --------------------------------------------------------------------------------

# функция возвращает значения настроек параметра для отправки значкения парметра на narodmon
# получает id параметра
# возвращает массив из 5 значений (circuitname_paramname,sensorname,sensorcomment,valueposition,prcmethod)
# если нет такого параметра или ошибка, то все параметры пустые

sub get_narodmon_param_data{

my $paramid = @_[0];
my @row = ("","","","","");

if ($paramid !~/^[0-9]+$/)
  {
	return @row;	
  }

my $this_sql_error = 0;
my $cnt = 0;

my $sth = $dbh->prepare("SELECT circuitname_paramname, sensorname, sensorcomment, valueposition, prcmethod FROM narodmon WHERE paramid = ?1") or $this_sql_error=1;
$sth->execute($paramid) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    @row = $sth->fetchrow_array();
    $sth->finish();
  }

# перекодируем комментарии к имени датчика из кодировки (UTF-8) в кодировку 1251   
$row[2] = encode('Windows-1251', $row[2]);

return @row;

}

# --------------------------------------------------------------------------------

# функция проверяет включено или выключено действие для определенного входа
# получает номер входа и id функции
# если включено возвращает 1, если выключено то 0, если ошибка то возвращает пусто

sub check_if_contact_fn_enabled{

my $this_inputnum = @_[0]*1;
my $this_fn_num   = @_[1]*1;

my $this_sql_error = 0;
my $enabled = "";

my $sth = $dbh->prepare("SELECT enabled FROM extcontact WHERE input_number = ?1 and prcfnid = ?2") or $this_sql_error = 1;
$sth->execute($this_inputnum, $this_fn_num) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
    $enabled = $row[0];
    $sth->finish();
  }

if ($enabled ne "0" and $enabled ne "1")
  {
	return "";
  }

return $enabled;

}

# --------------------------------------------------------------------------------

# функция формирует окончание для количества дней с момента запуска
# получает количество дней в виде цифры и возвращает его с окончанием (день, дней, дня)

sub generate_days_ending_text{

my $days = @_[0]*1;

my $n = abs($days) % 100;
my $n1 = $n % 10;

if ($n > 10 and $n < 20)
  {
	return "$days дней";
  }

if ($n1 > 1 and $n1 < 5)
  {
	return "$days дня";
  }

if ($n1 == 1)
  {
	return "$days день";
  }

return "$days дней";
}

# --------------------------------------------------------------------------------

# функция возвращает описание для параметра ebusd
# получает имя параметра
# если описание не найдено или ошибка - возвращает ""

sub get_param_value_description{

my $this_param_name = @_[0];

# просматриваем хэш доступных описаний значений параметров
#foreach my $tmp_param_value_desc (keys %param_value_desc)
foreach my $tmp_pattern (keys %param_value_desc)
  {
	# получаем шаблон
	#my $pattern = $param_value_desc{$tmp_param_value_desc};

 
	if ($this_param_name =~/$tmp_pattern/)
	  {
		return $param_value_desc{$tmp_pattern};
	  }
  }	

return "";

}

#-----------------------------------------------------------------------------------

# код обновления программы выделен в отдельную функцию
# получает путь к файлу обновления
# если путь пустой то обновление происхоит через загрузку локального файла
# если путь не пустой то значит файл был скачан из интернет
# возвращает текст диагностики (ошибка или успех)

sub program_update{

# путь к загруженному файлу обновления
my $code_update_archive_load_path = @_[0];

# возвращаемый текст диагностики
my $this_update_diagnostics = "";

# читаем список файлов из директории экспорта настроек регулятора
my @param_export_files = &read_subfile_names($param_export_files_dir); 

# в цикле проверяем нет ли процедуры экспорта (по наличию файла с расширением .export)
foreach my $filename (sort @param_export_files)
  {
	if ($filename =~/\.export$/)
	  {
		# происходит экспорт параметров регулятора - выходим
		return "<p class='errtext'><strong>Процедура обновления отменена</strong> т.к. происходит экспорт настроек регулятора</p>";
	  }
  }

# если происходит обновление через файл
if ($code_update_archive_load_path eq "")
  {
	# если файл не выбран
	if ($query->upload("code_update") eq "")
	  {
		return "<p class='errtext'><strong>Ошибка:</strong> не выбран файл обновления</p>";
	  }

	# проверяем расширение файла
	if (lc($query->param("code_update")) !~ /\.zip$/)
	  {
		return "<p class='errtext'><strong>Ошибка:</strong> неверный тип файла обновления</p>";
	  }

	# читаем содержимое файла в переменную
	binmode $fh;
	$fh = $query->upload("code_update");
	@fc = <$fh>;
	$fcc = join("",@fc);
	undef @fc;

	if ($fcc eq "")
	  {
		return "<p class='errtext'><strong>Ошибка:</strong> пустой файл обновления</p>";
	  }

	# файл обновления кода не пуст

	# путь сохранения временного файла архива с обновлением кода
	$code_update_archive_load_path = $webcontrol_tmp_dir."software_update_load.zip";
	
	# если присутствует временный файл с обновлением кода то удаляем его
	if (-e $code_update_archive_load_path)
	  {
		# удаление файла
		my $escaped_archive_path = &escape_bash($code_update_archive_load_path);
		eval {`sudo rm -f $escaped_archive_path`;};

		# проверяем наличие файла после удаления
		if (-e $code_update_archive_load_path)
		  {
			# ошибка при удалениии временного файла
			return "<p class='errtext'><strong>Ошибка:</strong> не удалось удалить старый временный файл</p>";  
		  }
	  }
	
	# по умолчанию влаг успешного сохранения выставлен
	my $success_save = 1;  

	# сохраняем архив с обновлением во временный файл
	open(FILE, ">".$code_update_archive_load_path) or $success_save = 0;
	binmode FILE;
	print FILE $fcc or $success_save = 0;
	close FILE;
	
	# если ошибка при записи файла 
	if ($success_save == 0)
	  {
		return "<p class='errtext'><strong>Ошибка:</strong> не удалось записать временный файл обновления</p>";
	  }

  }

### имеется путь к архиву с обновлением ###

# генерируем случайное имя поддиректории в tmp куда будем разархивировать обновление
my $tmp_extract_subdir_path = $webcontrol_tmp_dir.lc(&generate_rnd_string(10))."/";

# далее производим разархивирование
my $err_text = `sudo unzip -o -qq $code_update_archive_load_path -d $tmp_extract_subdir_path 2>&1`;

# если ошибки
if ($? != 0 or $err_text ne "")
  {
	$this_update_diagnostics = "<p class='errtext'><strong>Ошибка</strong> при разархивировании обновления</p>";
  }
else # успешное разархивирование
  {
	# флаг ошибки контрольного хэша
	my $hash_error = 0;
	
	# флаг обнаружения компонента
	my $update_component_found = 0;
	
	# проверяем контрольные суммы для компонентов обновления

	# папка cgi-bin
	if (-e $tmp_extract_subdir_path."cgi-bin.tar.gz" and -e $tmp_extract_subdir_path."cgi-bin.tar.gz.sig")
	  {
		if (&check_signature_using_sig_file($tmp_extract_subdir_path."cgi-bin.tar.gz.sig") == 1)
		  {
			$update_component_found = 1;
		  }
		else  
		  {
			$hash_error = 1;
		  }
	  }

	# папка html
	if (-e $tmp_extract_subdir_path."html.tar.gz" and -e $tmp_extract_subdir_path."html.tar.gz.sig" and $hash_error == 0)
	  {
		if (&check_signature_using_sig_file($tmp_extract_subdir_path."html.tar.gz.sig") == 1)
		  {
			$update_component_found = 1;
		  }
		else  
		  {
			$hash_error = 1;
		  }
	  }

	# конфигурация ebusd
	if (-e $tmp_extract_subdir_path."ebusd_config.zip" and -e $tmp_extract_subdir_path."ebusd_config.zip.sig" and $hash_error == 0)
	  {
		if (&check_signature_using_sig_file($tmp_extract_subdir_path."ebusd_config.zip.sig") == 1)
		  {
			$update_component_found = 1;
		  }
		else  
		  {
			$hash_error = 1;
		  }
	  }


	# проверяем наличие компонентов для обновления и ошибок проверки подписи
	
	# если нет ошибок проверки подписи 
	if ($hash_error == 0)
	  {
		# проверяем наличие компонентов для обновления
		if ($update_component_found == 1)
		  {
			# флаг успешного разархивирования
			my $untar_success = 1;
			
			# разархивируем компоненты обновления
			
			# если архив cgi-bin существует
			if (-e $tmp_extract_subdir_path."cgi-bin.tar.gz")
			  {
				my $tar_file_path = $tmp_extract_subdir_path."cgi-bin.tar.gz";
				my $destination_dir = $webserver_root_dir."cgi-bin/";
				
				# перед разархивированием удаляем содержимое папки cgi-bin за исключением файла recovery.cgi
				# удаление всех файлов и директорий из директории cgi-bin кроме файла recovery.cgi 
				eval {`sudo find $destination_dir ! -name recovery.cgi ! -path $destination_dir -delete`};
				
				# разархивируем скрипты в папку cgi-bin сохраняя права на файлы. 
				# Если в архиве находится файл recovery.cgi то он пропускается (чтобы не порушить резервное восстановление)
				# корневым элементом архива должна быть папка cgi-bin (элемент пути удаляется при разархивировании)
				my $err_text = `sudo tar -xzpf $tar_file_path -C $destination_dir --exclude='recovery.cgi' --strip-components=1 2>&1`;
				
				# если ошибки
				if ($? != 0 or $err_text ne "")
				  {
					$untar_success = 0;
				  }
			  }
			
			# если архив html существует
			if (-e $tmp_extract_subdir_path."html.tar.gz" and $untar_success == 1)
			  {
				my $tar_file_path = $tmp_extract_subdir_path."html.tar.gz";
				my $destination_dir = $webserver_root_dir."html/";
				
				# разархивируем содержимое папки html сохраняя права на файлы.
				# корневым элементом архива должна быть папка html (элемент пути удаляется при разархивировании)
				my $err_text = `sudo tar -xzpf $tar_file_path -C $destination_dir --strip-components=1 2>&1`;
				
				# если ошибки
				if ($? != 0 or $err_text ne "")
				  {
					$untar_success = 0;
				  }
			  }
			
			# проверяем статус, после чего добавляем в БД новые таблицы и выводим финалные уведомления
			if ($untar_success == 1)
			  {
				# если присутствуют команды SQL, то обновляем рабочие БД с целью создания новых таблиц (если это требуется)
				if (-e $sql_code_default)
				  {
					# создаем таблицы, отсутствующие в текущих БД (таблицы создаются без данных)
					eval {`sudo sqlite3 $sql_db ".timeout 1000" ".read $sql_code_default"`;};
				  }
				
				
				# если присутствуют команды SQL, то обновляем рабочие БД с целью создания новых таблиц (если это требуется)
				if (-e $sql_mq_code_default)
				  {
					# создаем таблицы, отсутствующие в текущих БД (таблицы создаются без данных)
					eval {`sudo sqlite3 $sql_mq_db ".timeout 1000" ".read $sql_mq_code_default"`;};
				  }
				
				# сообщение об успешном обновлении															
				$this_update_diagnostics = "<p class='oktext'><strong>Обновление успешно завершено</strong></p>";

				# если в обновлении есть файл с обновлением конфигурации ebusd, то необходимо обновить конфигурацию
				if (-e $tmp_extract_subdir_path."ebusd_config.zip")
				  {
					# запуск обновления и получения диагностики
					my $ebusd_config_update_diag = &update_ebusd_config($tmp_extract_subdir_path."ebusd_config.zip");

					# если ошибка
					if ($ebusd_config_update_diag =~/errtext/)
					  {
						# выводим сообщение об ошибке
						$this_update_diagnostics = $ebusd_config_update_diag;
					  }
					else
					  {
						# сообщение об успешном обновлении															
						$this_update_diagnostics = "<p class='oktext'><strong>Обновление успешно завершено</strong><br>Воспользуйтесь программой через 15-20 секунд.</p>";
					  }
				  }
			  }
			else # печаль
			  {
				$this_update_diagnostics = "<p class='errtext'><strong>Ошибка</strong> при установке обновления. Если возможно - попробуйте провести процедуру обновления еще раз или если программа неработоспособна - приступайте к процедуре аварийного восстановления.</p>";
			  }
		  }
		else
		  {
			$this_update_diagnostics = "<p class='errtext'><strong>Ошибка:</strong> отсутствуют компоненты для обновления</p>";
		  }
	  }
	else # ошибка проверки подписи
	  {
		$this_update_diagnostics = "<p class='errtext'><strong>Ошибка:</strong> не удалось подтвердить подлинность обновления</p>";
	  }
  }

# удаление разархивированных файлов вместе с временной папкой их содержащей
eval {`sudo rm -rf $tmp_extract_subdir_path`;};

# удаление файла загрузки кода
my $escaped_archive_path = &escape_bash($code_update_archive_load_path);
eval {`sudo rm -f $escaped_archive_path`;};

return $this_update_diagnostics;

}

#-----------------------------------------------------------------------------------

# функия содержит код для обновления конфигурации ebusd из zip-файла
# опционально получает путь к zip-файлу содержащему обновление конфигурации
# если путь пустой то использует загрузку файла из формы
# возвращает диагностику

sub update_ebusd_config{

# путь к загруженному файлу обновления
my $ebusd_config_update_archive_path = @_[0];

# сообщение диагностики
my $this_load_diagnostics = "";

# текст добавляемый в вывод диагностики при ошибке
my $diad_add = "";

# если происходит обновление через файл
if ($ebusd_config_update_archive_path eq "")
  {
	# если файл не выбран
	if ($query->upload("new_ebusd_database") eq "")
	  {
		return "<p class='errtext'><strong>Ошибка:</strong> не выбран файл обновления</p>";
	  }
	
	# проверяем расширение файла
	if (lc($query->param("new_ebusd_database")) !~ /\.zip$/)
	  {
		return "<p class='errtext'><strong>Ошибка:</strong> неверный тип файла обновления</p>";
	  }
	
	# читаем содержимое файла в переменную
	binmode $fh;
	$fh = $query->upload("new_ebusd_database");

	@fc = <$fh>;
	$fcc = join("",@fc);
	undef @fc;

	if ($fcc eq "")
	  {
		return "<p class='errtext'><strong>Ошибка:</strong> пустой файл обновления</p>";
	  }
	
	# файл обновления не пуст
	  
	# по умолчанию влаг успешного сохранения выставлен
	my $success_save = 1;  

	# добавление файла
	open(FILE, ">$ebusd_config_load_file_path") or $success_save = 0;
	binmode FILE;
	print FILE $fcc or $success_save = 0;
	close FILE;
	
	if ($success_save == 0)
	  {
		return "<p class='errtext'><strong>Ошибка:</strong> не удалось создать временный файл обновления.</p>";
	  }
  }
else # если файл уже загружен (обновление в составе комплексного обновления ПО) 
  {
	# заменяем путь по умолчанию на путь к загруженному файлу
	$ebusd_config_load_file_path = $ebusd_config_update_archive_path;
	
	# добавляем текст в диагностику
	$diad_add = " обновления базы EBUSD";
  }

### есть путь к загруженному файлу ###
		
# файл сохранен - проверяем формат архива (не поврежден ли) 
if (&check_zip_archive_extractable($ebusd_config_load_file_path) == 1)
  {
	# инициализируем текст ошибки
	my $extact_err_diagnostics = "";
	
	# файл в порядке - нужно проверить архив на наличие файлов с нужным расширением (если их нет то ошибка)
	# читаем список файлов архива 
	my $file_list = `sudo unzip -Z1 $ebusd_config_load_file_path`;

	# если ошибки
	if ($? != 0 or $file_list eq "")
	  {
		$extact_err_diagnostics = "невозможно получить список файлов обновления.";
	  }
	else
	  {							
		# инициализируем флаги нахождения в архиве файлов с нужным расширением
		my $ext_present = 0;
		my $unzip_options = "";

		# проверяем наличие файлов с нужным расширением (.csv и .inc)
		if ($file_list =~/\.csv$/gm) {$ext_present = 1; $unzip_options = $unzip_options." '*.csv'";}
		if ($file_list =~/\.inc$/gm) {$ext_present = 1; $unzip_options = $unzip_options." '*.inc'";}

		# можно производить разархивирование
		if ($ext_present == 1)
		  {
			# все в порядке - можно останавливать ebusd
			eval {`sudo systemctl stop ebusd 2>&1`;};
	
			# далее производим разархивирование
			my $err_text = `sudo unzip -uo -qq $ebusd_config_load_file_path -d $ebus_config_files_dir$unzip_options 2>&1`;

			# если ошибки
			if ($? != 0 or $err_text ne "")
			  {
				$extact_err_diagnostics = "неудачное разархивирование.";
			  }

			# запускаем ebusd
			eval {`sudo systemctl start ebusd 2>&1`;};
		  }
		else
		  {
			$extact_err_diagnostics = "архив не содержит файлов обновления.";
		  }
	  }
	  
	# выводим сообщение о завершении процедуры 
	if ($extact_err_diagnostics eq "")
	  {
		$this_load_diagnostics = "<p class='oktext'><strong>Обновление базы EBUSD завершено</strong>.<br>Воспользуйтесь программой через 15-20 секунд.</p>";	
	  }
	else # если ошибки
	  {
		$this_load_diagnostics = "<p class='errtext'><strong>Ошибка$diad_add:</strong> $extact_err_diagnostics</p>";
	  }					
  }	
else
  {
	$this_load_diagnostics = "<p class='errtext'><strong>Ошибка$diad_add:</strong> файл обновления поврежден</p>";
  }

# удаляем загруженный файл
my $escaped_ebusd_config_path = &escape_bash($ebusd_config_load_file_path);
eval {`sudo rm -f $escaped_ebusd_config_path`;};

# выводим диагностику	 
return $this_load_diagnostics;
	  
}

#-----------------------------------------------------------------------------------

# функция читает параметры запуска ebusd из конфигурационного файла
# ничего не получает, в случае ошибки возвращает пусто 

sub read_ebusd_runoptions_config{

# читаем файл конфигурации в массив
my $success_open = 1;

open(FILE, $ebusd_start_config_file) or $success_open = 0;
binmode FILE;
my @fc = <FILE>; 
close FILE;   

# если файл прочитан успешно просматриваем массив
if ($success_open == 1)
  {
	# далее в цикле ищем рабочую строку с параметрами EBUSD
	foreach my $string (@fc)
		{
			# ищем по шаблону строку с параметрами EBUSD
			if ($string =~ /^EBUSD_OPTS="(.*)"$/) 
			  {
				# если подходящая строка найдена то сохраняем прочитанные опции
				return $1;	
			  }
		}
  }

return "";

}

#-----------------------------------------------------------------------------------

# функция возвращает html с результатами поиска VR32 и настройками каскада
# ничего не получает, в случае ошибки или отсутсвия VR32 и настроенных теплогенераторов в каскаде (данные из БД) возвращает пусто 

sub generate_cascade_html{

# инициализируем возвращаемый html
my $result_html = "";

# читаем список обнаруженных устройств 
my @raw_data_array =  split(/\x{0a}/,&return_empty_on_error(&ebusctl("i")));

# debug
#push (@raw_data_array, 'address 18: slave #12, scanned "MF=Vaillant;ID=V32;SW=0117;HW=9802", loaded "vaillant/18.v32.csv"');
#push (@raw_data_array, 'address 78: slave #12, scanned "MF=Vaillant;ID=V32;SW=0117;HW=9802", loaded "vaillant/78.v32.csv"');

# инициализируем хэш найденных условных адресов VR32 
my %found_vr32_addresses = ();

# далее в цикле ищем подключенные VR32
foreach my $string (@raw_data_array)
	{
		# ищем по шаблону строку о найденном VR32
		if ($string =~ /loaded.+([a-fA-F0-9]{2})\.v32\.csv/)
		  {
			# если VR32 найден то получаем адрес по шине ebus
			my $found_vr32_bus_address = $1;	
			
			# преобразуем адрес по шине в условный адрес 
			my $vr32_address = $vr32_addresses{$found_vr32_bus_address};
			
			# если условный адрес не пустой то заносим его в хэш условных адресов
			if ($vr32_address ne "")
			  {
				$found_vr32_addresses{$vr32_address} = 1;
			  }
		  }
	}

# организуем цикл по всем возможным условным адресам
for ($rel_addr = 2; $rel_addr <= 8; $rel_addr+=1)
  {
	# читаем тип теплогенератора из БД (если есть)
	my $current_cascade_heater_type = &read_regulator_option("cascade_heater_".$rel_addr);

	# если в БД уже есть тип теплогенератора (т.е. он настроен) или он опознан по шине то выводим html с его параметрами и настройкой 
	if ($current_cascade_heater_type ne "" or $found_vr32_addresses{$rel_addr} == 1) 
	  {
		# читаем параметры теплогенератора в каскаде
		local($heater_status, $forward_line_temp, $return_line_temp) = &read_cascade_heater_params($rel_addr);
		
		# формируем выпадающий список типа теплогенератора
		local $cascade_heat_generator_type_selection_options = "";

		# подключаем хэш с базой данных по артикулам
		eval {require "./db/main_devices_database.cgi";};

		$series_name{"*supported"} = "семейство не определено";

		foreach my $series_code (sort keys %series_name) 
		  {
			my $selected = "";
			my $selected_sign = "";
			if ($series_code eq $current_cascade_heater_type)
			  {
				$selected = " selected";
				$selected_sign = " - выбрано";
			  }
			$cascade_heat_generator_type_selection_options = $cascade_heat_generator_type_selection_options."\n<option value=".'"'.$series_code.'"'.$selected.'>'.$series_name{$series_code}.$selected_sign.'</option>';
		  }

		# добавляем строку с настройками / параметрами теплогенератора в каскаде
		$result_html = $result_html.join("",&ssi_include($page_templates_dir."settings_cascade_string.html"));
	  }
  }

# возвращаем сформированный html
return $result_html;

}

#-----------------------------------------------------------------------------------

# функция создает html код строк выбора давления в системе
# если получает значение давления в барах (УМНОЖЕННОЕ НА 10) то выбирает его  

sub generate_syspress_selection_html {

# чтение входных параметров
my $selected_press = @_[0];

my $options_html = "";
my $syspress = 6;
my $default_selected = " selected";
my $match_found = 0;

while ($syspress <= 30)
  {
	my $selected = "";
	my $selected_sign = "";
	
	# если давление совпадает то выбираем значение
	if ($syspress == (int($selected_press)))
	  {
		# выбираем
		$selected = " selected";
		
		# добавляем признак выделения
		$selected_sign = " - текущая настройка";
		  
		# снимаем флаг отсутствия 
		$default_selected = "";
		
		# выставляем флаг нахождения совпадения
		$match_found = 1;
		
	  }
	# добавляем строку опций
	$options_html = $options_html.'<option value="'.$syspress.'"'.$selected.">".&narodmon_prc_function_1($syspress/10).$selected_sign."</option>\n";
	
	# увеличиваем температуру
	$syspress += 1;
  }

if ($match_found == 0)
  {
	# добавляем пункт когда значение не выбрано 
	$options_html = "<option value='0'".$default_selected.">выберите значение</option>\n".$options_html;
  }

return $options_html;

}

# --------------------------------------------------------------------------------

# функция создает html код списка приоритета NTFY сообщений
# получает код приоритета (3..5) и выбирает его по умолчанию
# если ничего не получает то выбирает приоритет 4

sub generate_ntfy_priority_selection_html {

# чтение входных параметров
my $priority_level = @_[0];

# по умолчанию уровень 4
if ($priority_level !~/^(3|4|5)$/)
  {
	$priority_level = 4;
  }

# хэш с данными по приоритету
my %priority_data = ();
$priority_data{3} = "стандартный";
$priority_data{4} = "высокий";
$priority_data{5} = "максимальный";

my $selection_html = "";

# цикл по всем значениям приоритета
foreach my $this_priority (sort keys %priority_data)
       {
		my $selected = ""; 
        my $selected_sign = ""; 
		
        # если приоритет совпадает с текущим
        if ($priority_level eq $this_priority)
          {
            $selected = " selected";
            $selected_sign = " - текущий";
		  }

		# добавляем строку в выпадающий список
        $selection_html = $selection_html."<option value='".$this_priority."'".$selected.">".$priority_data{$this_priority}.$selected_sign."</option>\n"; 
       }

return $selection_html;

}

# --------------------------------------------------------------------------------

# функция читает сообщение, находящееся в кэше ntfy сервера
# получает id размещеного сообщения
# возвращает текст сообщения или пусто (если ошибка или нет такого сообщения)

# текущие настройки ntfy читаются из БД уже внутри функции

sub ntfy_readmsg{

use MIME::Base64;
use Encode;
use JSON::MaybeXS;

# читаем входные параметры
my $msgid = @_[0];

# если сообщение пустое - сразу выходим
if ($msgid eq "")
  {
	return "";
  }

# инициализируем возвращаемое значение
my $message = "";

my $msgid_header = "--header=".&escape_bash("X-ID:".$msgid);

# читаем url уведомлений
my $ntfy_url = &read_notifications_option("ntfy_url");

# если полный путь к теме уведомлений неправильный то выходим 
if ($ntfy_url !~/^http(s)?:\/\/([\w-]+\.)+[\w]+\/([\w-]*)$/i) 
  {
	return "";
  }

$ntfy_url = &escape_bash($ntfy_url."/json");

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
my $json_reply = "";

# делаем запрос
eval {$json_reply = `sudo wget -q --tries=1 --timeout=$ntfy_timeout_sec --no-check-certificate --output-document - --header='X-Poll:1' $auth_header $msgid_header $ntfy_url`;};

if ($json_reply eq "")
  {
	return "";
  }

my $data_structure;

# превращаем json в структуру данных
eval {$data_structure = decode_json($json_reply);} or return ""; 

# получаем текст сообщения
eval {$message = $data_structure->{message};};

# преобразуем возвращаемый текст в кодировку 1251
$message = encode('Windows-1251', $message);

return $message;

}

# --------------------------------------------------------------------------------

# функция отправляет уведомление через ntfy сервер
# получает текст уведомления, вторым параметром (опционально) - email для уведомления
# возвращает: id размещеного уведомления или пусто (если ошибка)

# текущие настройки ntfy читаются из БД уже внутри функции

sub ntfy_send{

use MIME::Base64;
use Encode;
use JSON::MaybeXS;

# читаем входные параметры
my $message = @_[0];
my $email   = @_[1];

# инициализируем возвращаемое значение
my $msgid = "";

# если сообщение пустое - сразу выходим
if ($message eq "")
  {
	return "";
  }

# читаем url уведомлений
my $ntfy_url = &read_notifications_option("ntfy_url");

# если полный путь к теме уведомлений неправильный то выходим 
if ($ntfy_url !~/^http(s)?:\/\/([\w-]+\.)+[\w]+\/([\w-]*)$/i) 
  {
	return "";
  }

$ntfy_url = &escape_bash($ntfy_url);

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

# по умолчанию отправка email не требуется
my $email_header = "";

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

# тема сообщения
$title_header = "--header=".&escape_bash("Title: ".decode('Windows-1251', 'Уведомления Webcontrol'));
  
# перекодируем текст уведомления из кодировки 1251 в кодировку (UTF-8)  
$message = "--post-data=".&escape_bash(decode('Windows-1251', $message));

# заголовок включения условного форматирования
my $markdown_header = "--header='X-Markdown: 1'";

# инициализируем ответ
my $json_reply = "";

# делаем запрос
eval {$json_reply = `sudo wget -q --tries=1 --timeout=$ntfy_timeout_sec --no-check-certificate --output-document - $auth_header $priority_header $email_header $markdown_header $title_header $message $ntfy_url`;};

if ($json_reply eq "")
  {
	return "";
  }

my $data_structure;

# превращаем json в структуру данных
eval {$data_structure = decode_json($json_reply);} or return ""; 

# проверка наличия определенных ключей

# проверяем наличие ошибки
eval {$msgid = $data_structure->{id};};

# преобразуем возвращаемый текст в кодировку 1251
$msgid = encode('Windows-1251', $msgid);

return $msgid;

}

# --------------------------------------------------------------------------------