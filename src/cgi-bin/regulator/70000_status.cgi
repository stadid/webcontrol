# файл содержащий код для управления регулятором серии VRC700
# страница [состояние]

# некоторые параметры читаются в независимости от прав доступа и действия

# поверяем не находимся ли мы в ознакомительном режиме
&check_eval_limitations;

# читаем время и дату регулятора
local $reg_date = &ebusctl("read -f $regulator_busname Date");
$reg_date = &return_empty_on_error($reg_date); 
$reg_date =~ s/\x{0a}//g;

# читаем время регулятора
local $reg_time = &ebusctl("read -f $regulator_busname Time");
$reg_time = &return_empty_on_error($reg_time); 
$reg_time =~ s/\x{0a}//g;

# проверяем не включен ли один из глобальных режимов регулятора
local ($global_mode,$mode_end_date) = &check_regulator_global_mode($reg_date); 

# инициализируем сообщение глобального режима
local $global_mode_message = "";

# инициализируем сообщении о запланированных режимах
my $scheduled_mode_active = "";

# читаем начало и конец режима "отсутствие" и режима "планирование дней дома"
my ($daysaway_mode_start_date, $daysaway_mode_end_date) = &get_mode_start_end_dates("daysaway");
my ($daysathome_mode_start_date, $daysathome_mode_end_date) = &get_mode_start_end_dates("daysathome");

# проверяем запланированны ли эти режимы
if (&check_mode_scheduled($daysaway_mode_start_date, $daysaway_mode_end_date, $reg_date) eq "yes" or &check_mode_scheduled($daysathome_mode_start_date, $daysathome_mode_end_date, $reg_date) eq "yes")
  {
	$scheduled_mode_active = "<br><small><img src='/i/info.svg' style='vertical-align:middle' height='14' width='14'> есть запланированные режимы</small>";
  }

# если глобальный режим включен
if ($global_mode =~ /^(off|daysaway|daysathome)$/)
  {
	# если есть дата - добавляем
	if ($mode_end_date ne "")
	  {
		$mode_end_date = " по <strong>".$mode_end_date."</strong>";
	  }
	
	# выводим соответствующее сообщение о включенном режиме
	$global_mode_message = "<p style='margin-bottom: 0rem; margin-top:0rem;'><strong>специальный режим <a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managemodes&rnd=".$rnd."' $link_pageloader_js>".$zone_sfmode{$global_mode}."</a></strong>".$mode_end_date.$scheduled_mode_active."</p>";
  }
else # глобальный режим выключен
  {
	# выводим ссылку на управление режимами
	$global_mode_message = "<p style='margin-bottom: 0rem; margin-top:0rem;'><a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managemodes&rnd=".$rnd."' $link_pageloader_js>режимы работы системы</a>$scheduled_mode_active</p>";
  }

# сначала идет обработка различных действий
# если действие не выбрано то выводим основной html 


# выполняем различные действия 
if ($this_todo eq "managezone") ### управление зонами ###
 {
	# сразу проверяем уровень доступа ползователя
	if ($permissions_level > 0)
      {
		# читаем номер или тип зоны
		local $zone = $query->url_param('zone');

		if ($zone eq "")
		  {
			$zone = $query->param('zone');
		  }


		### зона ГВС ###

		# проверяем есть ли такая зона в конфигурации
		if ($zone eq "hwc" and (&read_regulator_option("hotwater_present") eq "yes"))
		  {
			# получаем специальный режим для текущей зоны
			my $this_zone_sfmode = &get_zone_sfmode_number("hwc");

			# отмена спец. режима для ГВС
			if ($global_mode eq "none" and $this_zone_sfmode =~ /^(1|2|3|4|5|6)$/ and $this_subaction eq "cancelsfmode") 
			  {
			  	# выключаем все спец. режимы (=0)
				&ebusctl("write $regulator_busname HwcSFMode 0");
				
				# задержка
				sleep(1);
			  }

			# изменяем режим работы зоны только если не включен глобальный режим и не включен sfmode для текущей зоны
			if ($global_mode eq "none" and $this_zone_sfmode eq "0") 
			  {
				# изменение режима зоны 
				if ($this_subaction eq "setzonemode" and $query->param('zonemode') =~ /^(0|1|2)$/)
				  {
					# записываем новый режим
					&ebusctl("write $regulator_busname HwcOpMode ".scalar $query->param('zonemode'));
				  
					# ВАЖНО! #
					# если после завершения процедуры записи параметра по ebus дальше близко по коду идет процедура чтения этого же самого параметра, 
					# то необходимо вводить задержку т.к. без задержки читается кэшированное старое значение
				  
					sleep(1);
				  }

				# включение режима "1х загрузка накопителя"
				if ($this_subaction eq "cylinderboost")
				  {
					# записываем новый специальный режим
					&ebusctl("write $regulator_busname HwcSFMode 6");
				  
					# ВАЖНО! #
					# если после завершения процедуры записи параметра по ebus дальше близко по коду идет процедура чтения этого же самого параметра, 
					# то необходимо вводить задержку т.к. без задержки читается кэшированное старое значение
				  
					sleep(1);
				  }

				# изменение настроек функции защиты от легионелл 
				if ($this_subaction eq "setlegionellasettings" and $query->param('legionella_mode') =~ /^(0|1|2|3|4|5|6|7|8)$/ and $query->param('legionella_time') =~/^[0-9]{1,3}$/ and ($query->param('legionella_time')*1) < 144)
				  {
					# записываем новый режим
					&ebusctl("write $regulator_busname HwcLegionellaDay ".scalar $query->param('legionella_mode'));
				  
					my $this_timeslot = $query->param('legionella_time')*1;
					
					# преобразум timeslot в часы и минуты
					my $hr = int($this_timeslot/6);
					my $min = ($this_timeslot - ($hr*6))*10;

					# записываем новое время выполнения
					&ebusctl("write $regulator_busname HwcLegionellaTime ".sprintf("%02d",$hr).":".sprintf("%02d",$min).":00");
					
					# ВАЖНО! #
					# если после завершения процедуры записи параметра по ebus дальше близко по коду идет процедура чтения этого же самого параметра, 
					# то необходимо вводить задержку т.к. без задержки читается кэшированное старое значение
				  
					sleep(1);
				  }
			  }
			
			# инициализируем переменные
			local $change_zone_mode_html = "";

			# в зависимости от комбинации режимов выводим разный html
			if ($global_mode =~ /^(off|daysaway|daysathome)$/) # включен один из глобальных режимов
			  {
				$change_zone_mode_html = "<center><br><p class='errtext'><img src='/i/error.svg' height='12' width='12'> изменение настроек приготовления горячей воды невозможно так как активен один из специальных режимов работы регулятора<br><br><a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managemodes&rnd=".$rnd."' class='button' $link_pageloader_js>режимы работы регулятора</a></p></center>";
			  }
			elsif($global_mode eq "none") # нет включенных глобальных режимов
			  {
				# проверяем включен ли специальный режим для зоны
				my $only_this_zone_sfmode = &get_zone_sfmode_number("hwc");
				
				if ($only_this_zone_sfmode =~ /^(1|2|3|4|5|6)$/) # спец. режим включен
				  {
					$change_zone_mode_html = "<center><p><br>Для текущей зоны<br>включен специальный режим<h4><strong>".$zone_sfmode{$only_this_zone_sfmode}."</strong></h4>Чтобы изменять настройки зоны<br>необходимо сначала отключить специальный режим<br><br><a href='/cgi-bin/webcontrol.cgi?exec=status&todo=managezone&subaction=cancelsfmode&zone=".$zone."&rnd=".$rnd."' class='button' $link_pageloader_js>отключить специальный режим</a></p></center>";
				  }
				elsif ($only_this_zone_sfmode eq "0") # спец. режим выключен
				  {
					# получаем текущий обычный режим работы зоны
					my $this_zone_mode = &get_zone_mode_number("hwc");
					
					# формируем выпадающий список режимов
					local $zone_mode_options = &generate_hwc_mode_selection_options($this_zone_mode);
					
					# выводим html для смены режима зоны
					$change_zone_mode_html = join("",&ssi_include($page_templates_dir."70000_manage_hwc_mode_select.html"));

					# если читаются параметры программы защиты от легионелл, то выводим информацию о настройках этой программы

					# читаем расписание запуска программы
					my $legionella_day = &return_empty_on_error(&ebusctl("read -f -n $regulator_busname HwcLegionellaDay"));

					# читаем время запуска программы
					my $legionella_time = &return_empty_on_error(&ebusctl("read -f $regulator_busname HwcLegionellaTime"));
					
					# убираем знак возврата строки
					chomp($legionella_day);
					chomp($legionella_time);

					# проверяем прочитались ли значения
					if ($legionella_day =~ /^(0|1|2|3|4|5|6|7|8)$/ and $legionella_time =~/^[0-9]{2}:[0-9]{2}:[0-9]{2}$/)
					  {
						local $legionella_html = "";
						
						# формируем выпадающий список текущего режима работы функции
						local $leginonella_mode_selection_html = &generate_legionella_working_mode_list_html($legionella_day);
						
						# формируем выпадающий список времени выполнения ф-ции защиты от легионелл
						local $legionella_time_selection_html = &generate_legionella_time_selection_list_html($legionella_time);
						
						# формируем html настроек функции 
						$change_zone_mode_html = $change_zone_mode_html.join("",&ssi_include($page_templates_dir."70000_legionella_func.html"));
					  }
				  }
			  }
			else # ошибка чтения режима
			  {
				$change_zone_mode_html = "<center><br><p class='errtext'><img src='/i/error.svg' height='12' width='12'> управление недоступно из-за невозможности чтения глобального режима регулятора</p></center>";
			  }
			
			local $hwc_contact_status ="";

			# читаем состояние управляющего входа для функции выключения ГВС (id=1)
			# значение 0 = контакт замкнут
			if (&read_control_contact_state_by_prcfnid("1") eq "0")
			  {
				$hwc_contact_status = "<p class='errtext'><img src='/i/infoor.svg' style='vertical-align:middle' height='14' width='14'> <strong>замкнут контакт блокировки ГВС</strong></p>"; 
			  }
			
			# собираем весь html управления зоной 
			$action_output = join("",&ssi_include($page_templates_dir."70000_manage_hwc_zone.html"));   
		  }

		### отопительная зона ###

		# если передается номер зоны
		if ($zone =~/^[0-9]{1}$/)
		  {
			# если мы в ознакомительном режиме то получаем минимальный номер зоны выбранный пользователем в настройках
			if ($eval_limitation == 1)
			  { 
				# если в случае ошибки будет возвращено нулевое значение, это приведет к невыполнению кода ниже т.к. условие не пройдет проверку на истиность
				$zone = &get_min_zone_number_selected_by_user;	
			  }

			# проверяем есть ли такая зона в конфигурации		
			if (&read_regulator_option("z".$zone."_present") eq "yes")
			  {
				# получаем специальный режим для текущей зоны
				my $this_zone_sfmode = &get_zone_sfmode_number($zone);

				# отмена спец. режима ДЛЯ ЗОНЫ
				if ($global_mode eq "none" and $this_zone_sfmode =~ /^(1|2|3|4|5|6)$/ and $this_subaction eq "cancelsfmode") 
				  {
					# выключаем все спец. режимы (=0)
					&ebusctl("write $regulator_busname z".$zone."SFMode 0");
					
					# задержка
					sleep(1);
				  }

				# изменяем режим работы зоны и устанавливает температуру режима Quick veto только если не включен глобальный режим и не включен sfmode для текущей зоны
				if ($global_mode eq "none" and $this_zone_sfmode eq "0") 
				  {
					# изменение режима зоны 
					if ($this_subaction eq "setzonemode" and $query->param('zonemode') =~ /^(0|1|2|3)$/)
					  {
						# записываем новый режим
						&ebusctl("write $regulator_busname z".$zone."OpMode ".scalar $query->param('zonemode'));
						
						sleep(1);
					  }

					# включение режима QuickVeto и установка температуры данного режима только если зона в режиме авто(1) и нет никаких спец. режимов
					if ($this_subaction eq "setvetomode" and &get_zone_mode_number($zone) eq "1" and $query->param('vetotemp') =~/^[0-9]{1,2}(|\.0|\.5)$/)
					  {
						# включаем режим QuickVeto (3)
						&ebusctl("write $regulator_busname z".$zone."SFMode 3");

						# записываем температуру режима QuickVeto
						&ebusctl("write $regulator_busname z".$zone.'QuickVetoTemp "'.scalar $query->param('vetotemp').'"');

						# ВАЖНО! #
						# если после завершения процедуры записи параметра по ebus дальше близко по коду идет процедура чтения этого же самого параметра, 
						# то необходимо вводить задержку т.к. без задержки читается кэшированное старое значение
					  
						sleep(1);
					  }
				  }
				
				# читаем имя зоны
				local $current_zone_name = &get_zone_name($zone);

				# инициализируем переменные
				local $change_zone_mode_html = "";
				local $set_quickveto_mode_html = "";

				# в зависимости от комбинации режимов выводим разный html
				if ($global_mode =~ /^(off|daysaway|daysathome)$/) # включен один из глобальных режимов
				  {
					$change_zone_mode_html = "<center><p class='errtext'><img src='/i/error.svg' height='12' width='12'> изменение настроек зоны невозможно так как активен один из глобальных специальных режимов работы регулятора<br><br><a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managemodes&rnd=".$rnd."' class='button' $link_pageloader_js>глобальные режимы работы регулятора</a></p></center>";
				  }
				elsif($global_mode eq "none") # нет включенных глобальных режимов
				  {
					# проверяем включен ли специальный режим для зоны
					my $only_this_zone_sfmode = &get_zone_sfmode_number($zone);
					
					if ($only_this_zone_sfmode =~ /^(1|2|3|4|5|6)$/) # спец. режим включен
					  {
						$change_zone_mode_html = "<center><p><br><br>Для текущей зоны<br>включен специальный режим<h4><strong>".$zone_sfmode{$only_this_zone_sfmode}."</strong></h4>Чтобы изменять настройки зоны<br>необходимо сначала отключить специальный режим<br><br><a href='/cgi-bin/webcontrol.cgi?exec=status&todo=managezone&subaction=cancelsfmode&zone=".$zone."&rnd=".$rnd."' class='button' $link_pageloader_js>отключить специальный режим</a></p></center>";
					  }
					elsif ($only_this_zone_sfmode eq "0") # спец. режим выключен
					  {
						# получаем текущий обычный режим работы зоны
						my $this_zone_mode = &get_zone_mode_number($zone);
						
						# формируем выпадающий список режимов
						local $zone_mode_options = &generate_hz_mode_selection_options($this_zone_mode);
						
						# выводим html для смены режима зоны
						$change_zone_mode_html = join("",&ssi_include($page_templates_dir."70000_manage_heating_zone_mode_select.html"));
						
						# если зона в режиме "авто"(1) то можем показывать html для режима QuickVeto
						if ($this_zone_mode eq "1" )
						  {
							# получаем температуру режима QuickVeto
							my $veto_temp = &ebusctl("read -f $regulator_busname z".$zone."QuickVetoTemp");
							$veto_temp = &return_empty_on_error($veto_temp); 

							# убираем возврат строки
							$veto_temp =~s /\x{0a}//g;
							
							# создаем список для выбора температуры режима QuickVeto
							local $veto_temp_options = &generate_zone_temperature_selection_string_list_html($veto_temp); 
							
							# выводим html для включения режима QuickVeto
							$set_quickveto_mode_html = join("",&ssi_include($page_templates_dir."70000_manage_heating_zone_veto_mode.html"));   
						  }
					  }
					else
					  {
						$change_zone_mode_html = "<center><br><p class='errtext'><img src='/i/error.svg' height='12' width='12'> не удалось прочитать текущий режим отопительной зоны.<br>Выполнение действия невозможно.</p></center>";
					  }
				  }
				else # ошибка чтения режима
				  {
					$change_zone_mode_html = "<center><br><p class='errtext'><img src='/i/error.svg' height='12' width='12'> управление недоступно из-за невозможности чтения глобального режима регулятора</p></center>";
				  }
			
				# собираем весь html управления зоной 
				$action_output = join("",&ssi_include($page_templates_dir."70000_manage_heating_zone.html"));   
			  }
		  }
	  }		  
	else # нет прав на выполнение
      {
		$action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
	  }
 }
else #### действий нет - показываем основной html ####
 {
	# инициализируем сообщение об ошибке
	local $regulator_date_time = "ошибка чтения";

	# если нет ошибки чтения времени и даты
	if ($reg_date ne "" and $reg_time ne "")
	  {
		$regulator_date_time = $reg_time."&nbsp;".$reg_date;
	  }

	# читаем текущую ошибку теплогенератора + регулятора
	local $current_system_error_html = &check_current_system_error_status;


	# читаем статус уведомления о техобслуживании и выводим соотвествующее предупреждение
	my $maintenance_due = &return_empty_on_error(&ebusctl("read -f -n $regulator_busname MaintenanceDue"));

	# убираем знак возврата строки
	chomp($maintenance_due);
	
	# если уведомление активно то выводим соотвествующее сообщение
	if ($maintenance_due eq "1")
	  {
		# далее читаем дату техобслуживания
		my $maintenence_date = &return_empty_on_error(&ebusctl("read -f $regulator_busname MaintenanceDate"));
		
		# убираем возврат строки
		chomp($maintenence_date);
			
		# если есть дата то выводим ее 
		if ($maintenence_date eq "")
		  {
			$current_system_error_html = $current_system_error_html."<p class='errtext'><img src='/i/maintenance.svg' style='vertical-align:middle' height='18' width='18'> <strong>напоминание о </strong> <a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=maintenencenotification&rnd=$rnd' class='errtextlink'>техобслуживании</a></p>";
		  }
		else
		  {
			$current_system_error_html = $current_system_error_html."<p class='errtext'><img src='/i/maintenance.svg' style='vertical-align:middle' height='18' width='18'> <a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=maintenencenotification&rnd=$rnd' class='errtextlink'>техобслуживание</a> <strong>$maintenence_date</strong></p>";
		  }
	  }


	# читаем темературу на улице
	local $outside_temp_value = &get_outside_temp;

	local $zone_status_html = "";

	# отображаем текущую температуру и влажность VRC700
	if (&read_regulator_option("show_700_temp_humidity") eq "yes")
	  {
		# читаем фактическую температуру VRC700
		my $regulator_temp_value = &get_zone_temp("vrc700");

		# выводим фактическую температуру зоны
		local $requlator_temp_humidity = "<h2 style='margin-bottom: 0; margin-top:0;'><strong>".$regulator_temp_value."<sup>o</sup>C</strong></h2>";
		
		# читаем относительную влажность воздуха VRC700 
		# хотя VRC700 может быть и не привязан к зоне, но параметр 1 позволяет читать влажность непосредственно из регулятора, даже без привязки
		my $regulator_humidity = &get_room_humidity_for_zone_mapping(1);  

		# если нет ошибки то выводим показания
		if ($regulator_humidity ne "")
		  {
			# убираем возврат строки
			chomp($regulator_humidity);
			
			# выводим фактическую температуру и влажность зоны
			$requlator_temp_humidity = "<h3 style='margin-bottom: 0rem;'><strong><img src='/i/humidity3.svg' width='16' height='16'><small><small>&nbsp; ".$regulator_humidity."%<br></small></small>".$regulator_temp_value."<sup>o</sup>C</strong></h3>";
		  }

		# выводим температуру и влажность 700-го
		$zone_status_html = $zone_status_html.join("",&ssi_include($page_templates_dir."70000_regulator_temp_humidity.html"));
	  }

	# счетчик отопительных зон
	my $zone_number = 1;

	# счетчик зон
	my $zone_counter = 0;

	# в цикле формируем html статуса по доступным отопительным зонам 
	while ($zone_number <= 9)
	  {
		# если зона доступна то генерируем html  с ее статусом
		if (&read_regulator_option("z".$zone_number."_present") eq "yes")
		  {
			if ($zone_counter < 1 or $eval_limitation == 0)
			  {
				# добавляем в меню выбранные зоны
				$zone_status_html = $zone_status_html.&generate_zone_status_html($zone_number);
			  }
			
			# увеличиваем счетчик
			$zone_counter += 1;
		  }
		# увеличиваем счетчик
		$zone_number += 1;
	  }

	# если мы в ознакомительном режиме и включено больше одной зоны
	if ($eval_limitation and $zone_counter > 1)
	  {
		$zone_status_html = $zone_status_html."<center><p class='errtext'><img src ='/i/preview.svg' width='46' height='46'><br>количество отображаемых отопительных зон<br>ограничено в ознакомительной версии</p></center><hr style='margin-bottom: 2rem; margin-top:2rem'>";
	  }


	# если есть приготовление горячей воды то добавляем его статус
	if (&read_regulator_option("hotwater_present") eq "yes")
	  {
		# добавляем статус ГВС
		$zone_status_html = $zone_status_html.&generate_hwc_status_html;

		# если есть циркуляция то добавляем статус циркуляционного насоса
		if (&read_regulator_option("circulation_present") eq "yes")
		  {
			# добавляем статус циркуляции
			$zone_status_html = $zone_status_html.&generate_circ_status_html;
		  }
	  }

	# выводим html страницы статуса
	$action_output = join("",&ssi_include($page_templates_dir."70000_status_page.html"));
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
 
# показываем страницу                
&show_page($page_templates_dir."page_template.html", $cookie_text);
 
# ================== тут кончается сказка и начинается чистая правда (sub begin) ====================

# функция читает фактическую температуру зоны
# получает номер зоны или "vrc700"
# в случае ошибки возвращает "--"

sub get_zone_temp {

# чтение входных параметров
my $this_zone_number = @_[0];

# если вместо номера зоны передается "vrc700" то тогда читаем температуру самого регулятора
if ($this_zone_number eq "vrc700")
  {
	$this_zone_number = "";
  }
else
  {
	$this_zone_number = "z".$this_zone_number;
  }

# читаем температуру из регулятора (т.к. может быть настроен сдвиг)
my $zone_temp = &ebusctl("read -f $regulator_busname ".$this_zone_number."RoomTemp");

# если ошибка то пусто
$zone_temp = &return_empty_on_error($zone_temp);

# при ошибке выводим прочерки
if ($zone_temp eq "")
  {
	return "--";
  }
 
 $zone_temp = &format_temperature($zone_temp);
 
return $zone_temp;

}

# --------------------------------------------------------------------------------

# функция создает html статуса зоны 
# получает номер зоны, в случае ошибки заполняет шаблон плейсхолдерами  

sub generate_zone_status_html {

# чтение входных параметров
local $this_zone_number = @_[0];

# инициализируем параметры
local $this_zone_name = "";

# читаем имя зоны
my $zone_name = &get_zone_name($this_zone_number);

# если имя не пусто то добавляем к заголовку
if ($zone_name ne "")
  {
	$this_zone_name = "<br><strong>".$zone_name."</strong>";
  }

# читаем желаемую температуру зоны
local $desired_zone_temp = &get_desired_zone_temp($this_zone_number);

# если температура 0.0 (отопление выключенно то убираем сообщение о желаемой температуре)
if ($desired_zone_temp eq "0.0")
  {
	$desired_zone_temp = "&nbsp;";
  }
else
  {
	$desired_zone_temp =  "желаемая<strong>&nbsp;$desired_zone_temp<sup>o</sup>C</strong>";  
  }
  

# инициализируем значение текущей температуры зоны
local $zone_temp = "<h5 style='margin-bottom:0.4rem; margin-top:0;'><strong>нет&nbsp;привязки</strong></h5>";

# читаем привязку зоны
my $zone_mapping = &get_zone_mapping($this_zone_number);

# проверяем привязана ли зона
if ($zone_mapping =~ /^[0-9]{1}$/ and ($zone_mapping*1) > 0)
  {
	# читаем фактическую температуру зоны
	my $zone_temp_value = &get_zone_temp($this_zone_number);

	# выводим фактическую температуру зоны
	$zone_temp = "<h2 style='margin-bottom: 0; margin-top:0;'><strong>".$zone_temp_value."<sup>o</sup>C</strong></h2>";
	
	# читаем относительную влажность воздуха
	my $zone_humidity = &get_room_humidity_for_zone_mapping($zone_mapping);  

	# если нет ошибки то выводим показания
	if ($zone_humidity ne "")
	  {
		# убираем возврат строки
		chomp($zone_humidity);
		
		# выводим фактическую температуру и влажность зоны
		$zone_temp = "<h3 style='margin-bottom: 0rem;'><strong><img src='/i/humidity3.svg' width='16' height='16'><small><small>&nbsp; ".$zone_humidity."%<br></small></small>".$zone_temp_value."<sup>o</sup>C</strong></h3>";
	  }
  }

# инициализируем переменные зоны
local $zone_mode_name = "----";
local $zone_mode_icon = "placeholder.svg";
local $zone_sfmode_name = "";
local $timewindow_end_time = "";

# проверяем не включен ли один из глобальных режимов
if ($global_mode =~ /^(off|daysaway|daysathome)$/)
  {
	$zone_mode_icon = "sfmode.svg";
  }
elsif ($global_mode eq "none") # глобальные режимы не активны
  {
	# сначала читаем специальный режим зоны и не равен ли он 0 (авто=выкл спец. режим)
	my $zone_sfmode_number = &get_zone_sfmode_number($this_zone_number);

	# проверяем включен ли спец. режим
	if ($zone_sfmode_number =~ /^(1|2|3|4|5|6)$/) # спец. режим включен
	  {
		$zone_mode_icon = "sfmode.svg";
		$zone_sfmode_name = "<p style='margin-bottom: 0rem; margin-top:0rem;'><strong>специальный режим: ".$zone_sfmode{$zone_sfmode_number}."</strong></p>";
	  }
	else # спец режим выключен
	  {
		# читаем текущий обыкновенный режим
		my $zone_mode_number = &get_zone_mode_number($this_zone_number);

		# если номер не пуст то выводим название режима и картинку
		if ($zone_mode_number ne "")
		  {
			# получаем имя текущего режима
			$zone_mode_name = $zone_operation_mode{$zone_mode_number};
			
			# если режим авто то надо по временному окну определить какое изображение выводить - день или ночь
			if ($zone_mode_number == 1)
			  {
				# проверяем внутри ли мы временного окна
				my ($inside_window, $period_end) = &are_we_inside_timewindow($this_zone_number, $reg_date, $reg_time);
				
				# если есть время окончания текущего периода-выводим
				if ($period_end ne "")
				  {
					$timewindow_end_time = "текущий режим до $period_end";
				  }
				
				if ($inside_window == 1)
				  {
					$zone_mode_icon = $zone_operation_mode_icon{2};	#день
				  }
				else
				  {
					$zone_mode_icon = $zone_operation_mode_icon{3};	#ночь
				  }
			  }
			else # другие режимы
			  {
				$zone_mode_icon = $zone_operation_mode_icon{$zone_mode_number};
			  }
		  }
	  }
  }
# возвращаем сформированный html зоны  
my $this_zone_html = join("",&ssi_include($page_templates_dir."70000_heating_zone_status.html"));   
 
return $this_zone_html;

}

# --------------------------------------------------------------------------------

# функция создает html статуса циркуляции ГВС 
# в случае ошибки заполняет шаблон плейсхолдерами  

sub generate_circ_status_html {

my $this_zone_html="";

local $circulation_status ="---";

# читаем статус циркуляционного насоса
my $circ_status = &ebusctl("read -f $regulator_busname -n HwcCircPumpStatus");

# если ошибка то пусто
$circ_status = &return_empty_on_error($circ_status);

# убираем возврат строки
$circ_status =~s /\x{0a}//g;

if ($circ_status eq "1")
  {
	$circulation_status = "ВКЛ."
  }
elsif ($circ_status eq "0")
  {
	$circulation_status = "ВЫКЛ."
  }

# возвращаем сформированный html зоны  
$this_zone_html = join("",&ssi_include($page_templates_dir."70000_circ_status.html"));   
 
return $this_zone_html;

}

# --------------------------------------------------------------------------------

# функция создает html статуса ГВС 
# в случае ошибки заполняет шаблон плейсхолдерами  

sub generate_hwc_status_html {

my $this_zone_html="";

local $current_hwc_temp ="--";
local $desired_hwc_temp ="--";

local $hwc_contact_status ="";

# читаем состояние управляющего входа для функции выключения ГВС (id=1)
# значение 0 = контакт замкнут
if (&read_control_contact_state_by_prcfnid("1") eq "0")
  {
	$hwc_contact_status = "<span class='errtext'><img src='/i/infoor.svg' style='vertical-align:middle' height='14' width='14'> <strong>замкнут контакт блокировки ГВС</strong></span>"; 
  }

# читаем текущую температуру бойлера
my $read_hwc_temp = &ebusctl("read -f $regulator_busname HwcStorageTemp");

# если ошибка то пусто
$read_hwc_temp  = &return_empty_on_error($read_hwc_temp);

if ($read_hwc_temp ne "")
  {
	# убираем возврат строки
	$read_hwc_temp =~s /\x{0a}//g;
	
	# присваиваем текущую темературу
    $current_hwc_temp = &format_temperature($read_hwc_temp);
  }

# читаем желаемую температуру ГВС
my $read_desired_temp = &ebusctl("read -f $regulator_busname HwcTempDesired");

# если ошибка то пусто
$read_desired_temp = &return_empty_on_error($read_desired_temp);

if ($read_desired_temp ne "")
  {
	# убираем возврат строки
	$read_desired_temp =~s /\x{0a}//g;
	
	# присваиваем текущую темературу
    $desired_hwc_temp = &format_temperature($read_desired_temp);
  }

local $zone_mode_name = "----";
local $zone_mode_icon = "placeholder.svg";
local $zone_sfmode_name = "";
local $timewindow_end_time = "";

# проверяем не включен ли один из глобальных режимов
if ($global_mode =~ /^(off|daysaway|daysathome)$/)
  {
	$zone_mode_icon = "sfmode.svg";
  }
elsif ($global_mode eq "none") # глобальные режимы не активны
  {
	# сначала читаем специальный режим зоны и не равен ли он 0 (авто=выкл спец. режим)
	my $zone_sfmode_number = &get_zone_sfmode_number("hwc");

	# проверяем включен ли спец. режим
	if ($zone_sfmode_number =~ /^(1|2|3|4|5|6)$/) # спец. режим включен
	  {
		$zone_mode_icon = "sfmode.svg";
		$zone_sfmode_name = "<p style='margin-bottom: 0rem; margin-top:0rem;'><strong>специальный режим: ".$zone_sfmode{$zone_sfmode_number}."</strong></p>";
	  }
	else # спец режим выключен
	  {
		# читаем текущий режим зоны 
		my $zone_mode_number = &get_zone_mode_number("hwc");
		
		# если номер не пуст то выводим название режима и картинку
		if ($zone_mode_number ne "")
		  {
			# получаем имя текущего режима
			$zone_mode_name = $hwc_operation_mode{$zone_mode_number};

			# если режим авто то надо по временному окну определить какое изображение выводить - кран с каплей или пустой
			if ($zone_mode_number == 1)
			  {
				# проверяем внутри ли мы временного окна
				my ($inside_window, $period_end) = &are_we_inside_timewindow("hwc", $reg_date, $reg_time);
				
				my $onoff="";
				
				# проверяем внутри ли мы временного окна
				if ($inside_window == 1)
				  {
					$zone_mode_icon = $hwc_operation_mode_icon{2};	#кран с каплей
					$onoff = "ВКЛ";
				  }
				else
				  {
					$zone_mode_icon = $hwc_operation_mode_icon{3};	#кран без капли
					$onoff = "ВЫКЛ";
				  }

				# если есть время окончания текущего периода-выводим
				if ($period_end ne "")
				  {
					$timewindow_end_time = "$onoff до $period_end";
				  }

			  }
			else # другие режимы
			  {
				$zone_mode_icon = $hwc_operation_mode_icon{$zone_mode_number};
			  }
		  }
	  }
  }

# возвращаем сформированный html зоны  
$this_zone_html = join("",&ssi_include($page_templates_dir."70000_hwc_status.html"));   

return $this_zone_html;

}

# --------------------------------------------------------------------------------

# функция создает html код списка режимов зоны отопления
# получает текущий код режима и выбирает его по умолчанию  

sub generate_hz_mode_selection_options {

# чтение входных параметров
my $current_zone_mode = @_[0];

my $selection_html = "";

# цикл по всем кодам режимов зоны
foreach my $mode_code (sort keys %zone_operation_mode)
       {
		my $selected = ""; 
        my $selected_sign = ""; 
		
        # если код режима совпадает с текущим
        if ($mode_code eq $current_zone_mode)
          {
            $selected = " selected";
            $selected_sign = " - текущий";
		  }

		# добавляем строку в выпадающий список
        $selection_html = $selection_html.'<option value="'.$mode_code.'"'.$selected.">".$zone_operation_mode{$mode_code}.$selected_sign."</option>\n"; 
       }

return $selection_html;

}

# --------------------------------------------------------------------------------

# функция создает html код списка режимов зоны ГВС
# получает текущий код режима и выбирает его по умолчанию  

sub generate_hwc_mode_selection_options {

# чтение входных параметров
my $current_zone_mode = @_[0];

my $selection_html = "";

# цикл по всем кодам режимов зоны
foreach my $mode_code (sort keys %hwc_operation_mode)
       {
		my $selected = ""; 
        my $selected_sign = ""; 
		
        # если код режима совпадает с текущим
        if ($mode_code eq $current_zone_mode)
          {
            $selected = " selected";
            $selected_sign = " - текущий";
		  }

		# добавляем строку в выпадающий список
        $selection_html = $selection_html.'<option value="'.$mode_code.'"'.$selected.">".$hwc_operation_mode{$mode_code}.$selected_sign."</option>\n"; 
       }

return $selection_html;

}

# --------------------------------------------------------------------------------
