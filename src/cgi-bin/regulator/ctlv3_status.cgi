# файл содержащий код для управления регулятором серии VRC720
# страница [состояние]

# некоторые параметры читаются в независимости от прав доступа и действия

# поверяем не находимся ли мы в ознакомительном режиме
&check_eval_limitations;

# читаем дату регулятора
local $reg_date = &return_empty_on_error(&ebusctl("read -f $regulator_busname Date"));

# читаем время регулятора
local $reg_time = &return_empty_on_error(&ebusctl("read -f $regulator_busname Time"));

# убираем возврат строки
$reg_date =~s /\x{0a}//g;
$reg_time =~s /\x{0a}//g;
 
# проверяем не включен ли один из глобальных режимов регулятора
local $global_mode = &check_regulator_global_mode; 

# флаг запланированного режима "отсутствие".
$away_mode_is_scheduled = 0;

# сначала идет обработка различных действий
# если действие не выбрано то выводим основной html 


### управление зонами ###

# выполняем различные действия 
if ($this_todo eq "managezone")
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
			# получаем код статуса для зоны
			my $this_zone_status = &get_zone_status_code("hwc");

			# получаем специальный режим для текущей зоны
			my $this_zone_sfmode = &get_zone_sfmode_number("hwc");

			# флаг необходимости перечитать SFMode (при его изменении)
			my $sfmode_reread_required = 0;
			
			# отмена спец. режима для ГВС
			if ($global_mode eq "none" and $this_zone_status !~ /^(|7)$/ and $this_zone_sfmode =~ /^(1|2|3|4|5|6)$/ and $this_subaction eq "cancelsfmode") 
			  {
			  	# необходимо будет перечитать SFMode
				$sfmode_reread_required = 1;
			
			  	# выключаем все спец. режимы (=0)
				&ebusctl("write $regulator_busname HwcSFMode 0");
				
				# задержка
				sleep(1);
			  }

			# изменяем режим работы зоны только если не включен глобальный режим, режим "отсутствие" а также не включен sfmode для текущей зоны
			if ($global_mode eq "none" and $this_zone_status !~ /^(|7)$/ and $this_zone_sfmode eq "0") 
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
				if ($this_subaction eq "cylinderboost" and &get_zone_mode_number("hwc") =~ /^(0|1)$/)
				  {
					# необходимо будет перечитать SFMode
					$sfmode_reread_required = 1;
										
					# записываем новый специальный режим
					&ebusctl("write $regulator_busname HwcSFMode 6");
				  
					# ВАЖНО! #
					# если после завершения процедуры записи параметра по ebus дальше близко по коду идет процедура чтения этого же самого параметра, 
					# то необходимо вводить задержку т.к. без задержки читается кэшированное старое значение
				  
					sleep(1);
				  }

				# изменение настроек функции защиты от легионелл 
				if ($this_subaction eq "setlegionellasettings" and $query->param('legionella_mode') =~ /^(0|1|2|3|4|5|6|7|8)$/ and $query->param('legionella_time') =~/^\d{1,3}$/ and ($query->param('legionella_time')*1) < 144)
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
			if ($global_mode eq "off") # включен один из глобальных режимов
			  {
				$change_zone_mode_html = "<center><br><p class='errtext'><img src='/i/error.svg' height='12' width='12'> изменение настроек приготовления горячей воды невозможно так как активен режим ".'"'.$zone_sfmode{"off"}.'"'."<br><br><a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managemodes&rnd=".$rnd."' class='button' $link_pageloader_js>режимы работы регулятора</a></p></center>";
			  }
			elsif($global_mode eq "none") # нет включенных глобальных режимов
			  {
				if ($this_zone_status eq "7") # включен режим "отсутствие"
				  {
					$change_zone_mode_html = "<center><p class='errtext'><img src='/i/error.svg' height='12' width='12'> изменение настроек приготовления горячей воды невозможно так как для данной зоны активен режим ".'"'.$zone_sfmode{"away"}.'".'."<br><br><a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managemodes&rnd=".$rnd."' class='button' $link_pageloader_js>режимы работы регулятора</a></p></center>";
				  }
				elsif ($this_zone_status =~ /^\d{1,2}$/) # режим "отсутствие" выключен
				  {
					# если были изменения необходимо перечитать SFMode
					if ($sfmode_reread_required)
					  {
						# проверяем включен ли специальный режим для зоны
						$this_zone_sfmode = &get_zone_sfmode_number("hwc");
					  }
				
					# проверяем включен ли специальный режим
					if ($this_zone_sfmode =~ /^(1|2|3|4|5|6)$/) # спец. режим включен
					  {
						$change_zone_mode_html = "<center><p><br><br>Для приготовления горячей воды<br>включен специальный режим<h4><strong>".$zone_sfmode{$this_zone_sfmode}."</strong></h4>Чтобы изменять настройки зоны<br>необходимо сначала отключить специальный режим<br><br><a href='/cgi-bin/webcontrol.cgi?exec=status&todo=managezone&subaction=cancelsfmode&zone=".$zone."&rnd=".$rnd."' class='button' $link_pageloader_js>отключить специальный режим</a></p></center>";
					  }				
					elsif ($this_zone_sfmode eq "0") # спец. режим выключен
					  {
						# получаем текущий обычный режим работы зоны
						my $this_zone_mode = &get_zone_mode_number("hwc");
						
						# формируем выпадающий список режимов
						local $zone_mode_options = &generate_hwc_mode_selection_options($this_zone_mode);
						
						# выводим html для смены режима зоны
						$change_zone_mode_html = join("",&ssi_include($page_templates_dir."ctlv2_manage_hwc_mode_select.html"));
						
						# добавляем включение однократного нагрева накопителя если режим не "вручную"
						if ($this_zone_mode =~ /^(0|1)$/)
						  {
							$change_zone_mode_html = $change_zone_mode_html.join("",&ssi_include($page_templates_dir."ctlv2_manage_hwc_cylinder_boost.html"));
						  }

						# если читаются параметры программы защиты от легионелл, то выводим информацию о настройках этой программы

						# читаем расписание запуска программы
						my $legionella_day = &return_empty_on_error(&ebusctl("read -f -n $regulator_busname HwcLegionellaDay"));

						# читаем время запуска программы
						my $legionella_time = &return_empty_on_error(&ebusctl("read -f $regulator_busname HwcLegionellaTime"));
						
						# убираем знак возврата строки
						chomp($legionella_day);
						chomp($legionella_time);

						# проверяем прочитались ли значения
						if ($legionella_day =~ /^(0|1|2|3|4|5|6|7|8)$/ and $legionella_time =~/^\d{2}:\d{2}:\d{2}$/)
						  {
							local $legionella_html = "";
							
							# формируем выпадающий список текущего режима работы функции
							local $leginonella_mode_selection_html = &generate_legionella_working_mode_list_html($legionella_day);
							
							# формируем выпадающий список времени выполнения ф-ции защиты от легионелл
							local $legionella_time_selection_html = &generate_legionella_time_selection_list_html($legionella_time);
							
							# формируем html настроек функции 
							$change_zone_mode_html = $change_zone_mode_html.join("",&ssi_include($page_templates_dir."ctlv2_legionella_func.html"));
						  }	
					  }				
					else # ошибка чтения sfmode
					  {
						$change_zone_mode_html = "<center><br><p class='errtext'><img src='/i/error.svg' height='12' width='12'> управление недоступно из-за невозможности чтения текущего режима приготовления горячей воды</p></center>";
					  }
				  }
				else # ошибка чтения стауса зоны
				  {
					$change_zone_mode_html = "<center><br><p class='errtext'><img src='/i/error.svg' height='12' width='12'> управление недоступно из-за невозможности чтения текущего состояния приготовления горячей воды</p></center>";
				  }
			  }
			else # ошибка чтения глобального режима 
			  {
				$change_zone_mode_html = "<center><br><p class='errtext'><img src='/i/error.svg' height='12' width='12'> управление недоступно из-за невозможности чтения режима регулятора</p></center>";
			  }

			local $hwc_contact_status ="";

			# читаем состояние управляющего входа для функции выключения ГВС (id=1)
			# значение 0 = контакт замкнут
			if (&read_control_contact_state_by_prcfnid("1") eq "0")
			  {
				$hwc_contact_status = "<p class='errtext'><img src='/i/infoor.svg' style='vertical-align:middle' height='14' width='14'> <strong>замкнут контакт блокировки ГВС</strong></p>"; 
			  }
			
			# собираем весь html управления зоной 
			$action_output = join("",&ssi_include($page_templates_dir."ctlv2_manage_hwc_zone.html"));   
		  }


		### отопительная зона ###

		# если передается номер зоны
		if ($zone =~/^\d{1}$/)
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
				# получаем код статуса для зоны
				my $this_zone_status = &get_zone_status_code($zone);

				# получаем специальный режим для текущей зоны
				my $this_zone_sfmode = &get_zone_sfmode_number($zone);

				# флаг необходимости перечитать SFMode (при его изменении)
				my $sfmode_reread_required = 0;

				# отмена спец. режима ДЛЯ ЗОНЫ
				if ($global_mode eq "none" and $this_zone_status !~ /^(|7)$/ and $this_zone_sfmode =~ /^(1|2|3|4|5|6)$/ and $this_subaction eq "cancelsfmode") 
				  {
					# необходимо будет перечитать SFMode
					$sfmode_reread_required = 1;
					
					# выключаем все спец. режимы (=0)
					&ebusctl("write $regulator_busname z".$zone."SFMode 0");
					
					# задержка
					sleep(1);
				  }

				# изменяем режим работы зоны и устанавливаем время окончания и температуру режима Quick veto только если не включен глобальный режим, зона не в режиме "отсутствие" и не включен sfmode
				if ($global_mode eq "none" and $this_zone_status !~ /^(|7)$/ and $this_zone_sfmode eq "0") 
				  {
					# изменение режима зоны 
					if ($this_subaction eq "setzonemode" and $query->param('zonemode') =~ /^(0|1|2)$/)
					  {
						# записываем новый режим
						&ebusctl("write $regulator_busname z".$zone."OpModeHeating ".scalar $query->param('zonemode'));
					  }

					# включение режима QuickVeto, установка длительности и температуры данного режима только если зона в режиме "рег по врем." (1) и нет никаких спец. режимов
					if ($this_subaction eq "setvetomode" and &get_zone_mode_number($zone) eq "1" and $query->param('vetotemp') =~/^\d{1,2}(|\.0|\.5)$/ and $query->param('vetoduration') =~/^\d{1,2}$/ and ($query->param('vetoduration')*1) > 0 and ($query->param('vetoduration')*1) < 25)
					  {
						# необходимо будет перечитать SFMode
						$sfmode_reread_required = 1;
						
						# записываем температуру режима QuickVeto
						&ebusctl("write $regulator_busname z".$zone.'QuickVetoTemp "'.scalar $query->param('vetotemp').'"');

						# преобразуем полученное из формы значение длительности режима в часы
						my $veto_duration = $query->param('vetoduration')*0.5;
						
						# в 720 регуляторе включение режима QuickVeto происходит при записи его продолжительности, при этом SFMode автоматически выставляется в 3
						&ebusctl("write $regulator_busname z".$zone."QuickVetoDuration ".$veto_duration);
															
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
				if ($global_mode eq "off") # включен один из глобальных режимов
				  {
					$change_zone_mode_html = "<center><p class='errtext'><img src='/i/error.svg' height='12' width='12'> изменение настроек зоны невозможно так как активен режим ".'"'.$zone_sfmode{"off"}.'"'."<br><br><a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managemodes&rnd=".$rnd."' class='button' $link_pageloader_js>режимы работы регулятора</a></p></center>";
				  }
				elsif($global_mode eq "none") # нет включенных глобальных режимов
				  {
					if ($this_zone_status eq "7") # включен режим "отсутствие"
					  {
						$change_zone_mode_html = "<center><p class='errtext'><img src='/i/error.svg' height='12' width='12'> изменение настроек зоны невозможно так как для данной зоны активен режим ".'"'.$zone_sfmode{"away"}.'".'."<br><br><a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managemodes&rnd=".$rnd."' class='button' $link_pageloader_js>режимы работы регулятора</a></p></center>";
					  }
					elsif ($this_zone_status =~ /^\d{1,2}$/) # режим "отсутствие" выключен
					  {
						# если были изменения необходимо перечитать SFMode
						if ($sfmode_reread_required)
						  {
							# проверяем включен ли специальный режим для зоны
							$this_zone_sfmode = &get_zone_sfmode_number($zone);
						  }
						
						# проверяем включен ли специальный режим
						if ($this_zone_sfmode =~ /^(1|2|3|4|5|6)$/) # спец. режим включен
						  {
							my $mode_end_time = "";
							
							# если режим quick veto то выводим время окончания режима
							if ($this_zone_sfmode eq "3")
							  {
								# читаем время завершения
								my $quick_veto_end_time = &return_empty_on_error(&ebusctl("read -f  $regulator_busname z".$zone."QuickVetoEndTime"));
						
								# убираем секунды из времени (если присутствуют)
								if ($quick_veto_end_time =~ /^(\d{1,2}):(\d{1,2})/)
								  {
									$mode_end_time ="<small><br>окончание в ".$1.":".$2."</small>";
								  }
							  }
							
							$change_zone_mode_html = "<center><p><br><br>Для текущей зоны<br>включен специальный режим<h4><strong>".$zone_sfmode{$this_zone_sfmode}."</strong>$mode_end_time</h4>Чтобы изменять настройки зоны<br>необходимо сначала отключить специальный режим<br><br><a href='/cgi-bin/webcontrol.cgi?exec=status&todo=managezone&subaction=cancelsfmode&zone=".$zone."&rnd=".$rnd."' class='button' $link_pageloader_js>отключить специальный режим</a></p></center>";
						  }
						elsif ($this_zone_sfmode eq "0") # спец. режим выключен
						  {
							# получаем текущий обычный режим работы зоны
							my $this_zone_mode = &get_zone_mode_number($zone);
							
							# формируем выпадающий список режимов
							local $zone_mode_options = &generate_hz_mode_selection_options($this_zone_mode);
							
							# выводим html для смены режима зоны
							$change_zone_mode_html = join("",&ssi_include($page_templates_dir."ctlv2_manage_heating_zone_mode_select.html"));
							
							# если зона в режиме "рег.по врем"(1) то можем показывать html для режима QuickVeto
							if ($this_zone_mode eq "1" )
							  {
								# получаем температуру режима QuickVeto
								my $veto_temp = &return_empty_on_error(&ebusctl("read -f $regulator_busname z".$zone."QuickVetoTemp"));
								
								# убираем возврат строки
								$veto_temp =~s /\x{0a}//g;
								
								# создаем список для выбора температуры режима QuickVeto
								local $veto_temp_options = &generate_zone_temperature_selection_string_list_html($veto_temp); 
								
								# выводим html для включения режима QuickVeto
								$set_quickveto_mode_html = join("",&ssi_include($page_templates_dir."ctlv2_manage_heating_zone_veto_mode.html"));   
							  }
						  }
						else # ошибка чтения sfmode
						  {
							$change_zone_mode_html = "<center><br><p class='errtext'><img src='/i/error.svg' height='12' width='12'> управление недоступно из-за невозможности чтения текущего режима отопительной зоны</p></center>";
						  }
					  }
					else # ошибка чтения стауса зоны
					  {
						$change_zone_mode_html = "<center><br><p class='errtext'><img src='/i/error.svg' height='12' width='12'> управление недоступно из-за невозможности чтения текущего состояния отопительной зоны</p></center>";
					  }
				  }
				else # ошибка чтения глобального режима 
				  {
					$change_zone_mode_html = "<center><br><p class='errtext'><img src='/i/error.svg' height='12' width='12'> управление недоступно из-за невозможности чтения режима регулятора</p></center>";
				  }
					
				# собираем весь html управления зоной 
				$action_output = join("",&ssi_include($page_templates_dir."ctlv2_manage_heating_zone.html"));   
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

	# читаем темературу на улице
	local $outside_temp_value = &get_outside_temp;

	local $zone_status_html = "";

	# отображаем текущую температуру и влажность VRC720
	if (&read_regulator_option("show_720_temp_humidity") eq "yes")
	  {
		# читаем фактическую температуру VRC720
		my $regulator_temp_value = &get_zone_temp("regulator");

		# выводим фактическую температуру зоны
		$requlator_temp_humidity = "<h2 style='margin-bottom: 0; margin-top:0;'><strong>".$regulator_temp_value."<sup>o</sup>C</strong></h2>";
		
		# читаем относительную влажность воздуха VRC720 
		my $regulator_humidity = &get_zone_humidity("regulator");  

		# если нет ошибки то выводим показания
		if ($regulator_humidity ne "")
		  {
			# убираем возврат строки
			chomp($regulator_humidity);
			
			# выводим фактическую температуру и влажность зоны
			$requlator_temp_humidity = "<h3 style='margin-bottom: 0rem;'><strong><img src='/i/humidity3.svg' width='16' height='16'><small><small>&nbsp; ".$regulator_humidity."%<br></small></small>".$regulator_temp_value."<sup>o</sup>C</strong></h3>";
		  }

		# выводим температуру и влажность 720-го
		$zone_status_html = $zone_status_html.join("",&ssi_include($page_templates_dir."72000_regulator_temp_humidity.html"));
	  }

	# номера отопительных зон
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

	# инициализируем сообщении о запланированных режимах
	my $scheduled_mode_active = "";

	# проверяем запланирован ли режим "отсутствие" хотя бы для одной из зон
	if ($away_mode_is_scheduled == 1)
	  {
		$scheduled_mode_active = "<br><small><img src='/i/info.svg' style='vertical-align:middle' height='14' width='14'> есть запланированные режимы</small>";
	  }

	# инициализируем сообщение глобального режима
	local $global_mode_message = "";

	# если глобальный режим включен
	if ($global_mode eq "off")
	  {
		# выводим соответствующее сообщение о включенном режиме
		$global_mode_message = "<p style='margin-bottom: 0rem; margin-top:0rem;'><strong>специальный режим <a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managemodes&rnd=".$rnd."' $link_pageloader_js>".$zone_sfmode{$global_mode}."</a></strong>".$scheduled_mode_active."</p>";
	  }
	else # глобальный режим выключен
	  {
		# выводим ссылку на управление режимами
		$global_mode_message = "<p style='margin-bottom: 0rem; margin-top:0rem;'><a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managemodes&rnd=".$rnd."' $link_pageloader_js>режимы работы системы</a>$scheduled_mode_active</p>";
	  }

	# выводим html страницы статуса
	$action_output = join("",&ssi_include($page_templates_dir."ctlv2_status_page.html"));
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
# в случае ошибки возвращает "--"

sub get_zone_temp {

# чтение входных параметров
my $this_zone_number = @_[0];

# если вместо номера зоны передается "regulator" то тогда читаем температуру самого регулятора
if ($this_zone_number eq "regulator")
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

# функция читает относительную влажность воздуха зоны
# в случае ошибки возвращает "--"

sub get_zone_humidity {

# чтение входных параметров
my $this_zone_number = @_[0];

# если вместо номера зоны передается "regulator" то тогда читаем температуру самого регулятора
if ($this_zone_number eq "regulator")
  {
	$this_zone_number = "";
  }
else
  {
	$this_zone_number = "z".$this_zone_number;
  }

# читаем относительную влажность воздуха
my $zone_humidity = &ebusctl("read -f $regulator_busname ".$this_zone_number."RoomHumidity");

# если ошибка то пусто
$zone_humidity = &return_empty_on_error($zone_humidity);

# при ошибке выводим прочерки
if ($zone_humidity eq "")
  {
	return "--";
  }
 
chomp ($zone_humidity);
 
return $zone_humidity;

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
if ($zone_mapping =~ /^\d{1}$/ and ($zone_mapping*1) > 0)
  {
	# читаем фактическую температуру и влажность зоны
	$zone_temp = "<h3 style='margin-bottom: 0rem;'><strong><img src='/i/humidity3.svg' width='16' height='16'><small><small>&nbsp; ".&get_zone_humidity($this_zone_number)."%<br></small></small>".&get_zone_temp($this_zone_number)."<sup>o</sup>C</strong></h3>";
  }


# инициализируем переменные зоны
local $zone_mode_name = "----";
local $zone_mode_icon = "placeholder.svg";
local $zone_sfmode_name = "";
local $timewindow_end_time = "";


# проверяем не включен ли один из глобальных режимов
if ($global_mode eq "off")
  {
	$zone_mode_icon = "sfmode.svg";
  }
elsif ($global_mode eq "none") # глобальные режимы не активны
  {
	# читаем код статуса для зоны
	my $zone_status_number = &get_zone_status_code($this_zone_number);	
		
	# проверяем включен ли режим отсутствие
	if ($zone_status_number eq "7") # включен режим отсутствие 
	  {	
		# инициализируем дату и время окончания режима
		my $mode_end_date_time = "";
		
		# читаем дату и время завершения режима "отсутствие"
		my ($hr, $min, $day, $month, $year) = &get_away_mode_date_time($this_zone_number, "end");

		# если дата и время прочитались успешно (любой элемент массива не может быть пустым)
		if ($hr ne "")
		  {
			$mode_end_date_time =" по <strong>$day.$month.$year, $hr:$min</strong>";
		  }

		$zone_mode_icon = "sfmode.svg";
		$zone_sfmode_name = "<p style='margin-bottom: 0rem; margin-top:0rem;'><strong>режим <a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managemodes&rnd=$rnd' $link_pageloader_js>".$zone_sfmode{"away"}."</a></strong>$mode_end_date_time</p>";
	  }
	elsif ($zone_status_number =~ /^\d{1,2}$/) # режим "отсутствие" не включен 
	  {	
		# проводим проверку на запланированный режим "отсутствие" только если для других зон режимы не запланированы
			if ($away_mode_is_scheduled == 0)
			  {
				if ((&check_away_mode_is_scheduled($this_zone_number, $reg_date, $reg_time))[0] eq "yes")
				  {
					$away_mode_is_scheduled = 1;
				  }
			  }
		
		# читаем специальный режим зоны и не равен ли он 0 (авто=выкл спец. режим)
		my $zone_sfmode_number = &get_zone_sfmode_number($this_zone_number);

		# проверяем включен ли спец. режим
		if ($zone_sfmode_number != 0)
		  {
			my $mode_end_time = "";
							
			# если режим quick veto то выводим время окончания режима
			if ($zone_sfmode_number eq "3")
			  {
				# читаем время завершения
				my $quick_veto_end_time = &return_empty_on_error(&ebusctl("read -f  $regulator_busname z".$this_zone_number."QuickVetoEndTime"));
		
				# убираем секунды из времени (если присутствуют)
				if ($quick_veto_end_time =~ /^(\d{1,2}):(\d{1,2})/)
				  {
					$mode_end_time =" до <strong>".$1.":".$2."</strong>";
				  }
			  }
			
			$zone_mode_icon = "sfmode.svg";
			$zone_sfmode_name = "<p style='margin-bottom: 0rem; margin-top:0rem;'><strong>режим ".'"'.$zone_sfmode{$zone_sfmode_number}.'"'."</strong>$mode_end_time</p>";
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
						$zone_mode_icon = $zone_operation_mode_icon{"day"};	# внутри окна (день)
					  }
					elsif($inside_window == 0)
					  {
						$zone_mode_icon = $zone_operation_mode_icon{"night"}; # вне окна (ночь)
					  }
					else
					  {
						$zone_mode_icon = "clock.svg"; # ошибка определния
					  }
				  }
				else # другие режимы
				  {
					$zone_mode_icon = $zone_operation_mode_icon{$zone_mode_number};
				  }
			  }
		  }
	  }
  }
# возвращаем сформированный html зоны  
my $this_zone_html = join("",&ssi_include($page_templates_dir."ctlv2_heating_zone_status.html"));   
 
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
my $this_zone_html = join("",&ssi_include($page_templates_dir."ctlv2_circ_status.html"));   
 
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
if ($global_mode eq "off")
  {
	$zone_mode_icon = "sfmode.svg";
  }
elsif ($global_mode eq "none") # глобальные режимы не активны
  {
	# читаем код статуса для зоны
	my $zone_status_number = &get_zone_status_code("hwc");	
		
	# проверяем включен ли режим отсутствие
	if ($zone_status_number eq "7") # включен режим отсутствие 
	  {	
		# инициализируем дату и время окончания режима
		my $mode_end_date_time = "";
		
		# читаем дату и время завершения режима "отсутствие"
		my ($hr, $min, $day, $month, $year) = &get_away_mode_date_time("hwc", "end");

		# если дата и время прочитались успешно (любой элемент массива не может быть пустым)
		if ($hr ne "")
		  {
			$mode_end_date_time =" по <strong>$day.$month.$year, $hr:$min</strong>";
		  }

		$zone_mode_icon = "sfmode.svg";
		$zone_sfmode_name = "<p style='margin-bottom: 0rem; margin-top:0rem;'><strong>режим <a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managemodes&rnd=$rnd' $link_pageloader_js>".$zone_sfmode{"away"}."</a></strong>$mode_end_date_time</p>";
	  }
	elsif ($zone_status_number =~ /^\d{1,2}$/) # режим "отсутствие" не включен 
	  {	
		# проводим проверку на запланированный режим "отсутствие" только если для других зон режимы не запланированы
		if ($away_mode_is_scheduled == 0)
		  {
			if ((&check_away_mode_is_scheduled("hwc", $reg_date, $reg_time))[0] eq "yes")
			  {
				$away_mode_is_scheduled = 1;
			  }
		  }
		
		# читаем специальный режим зоны и не равен ли он 0 (авто=выкл спец. режим)
		my $zone_sfmode_number = &get_zone_sfmode_number("hwc");

		# проверяем включен ли спец. режим
		if ($zone_sfmode_number != 0)
		  {
			$zone_mode_icon = "sfmode.svg";
			$zone_sfmode_name = "<p style='margin-bottom: 0rem; margin-top:0rem;'><strong>режим ".'"'.$zone_sfmode{$zone_sfmode_number}.'"'."</strong></p>";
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
					elsif($inside_window == 0)
					  {
						$zone_mode_icon = $hwc_operation_mode_icon{3};	#кран без капли
						$onoff = "ВЫКЛ";
					  }
					else
					  {
						$zone_mode_icon = "clock.svg"; # ошибка определния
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
  }

# возвращаем сформированный html зоны  
my $this_zone_html = join("",&ssi_include($page_templates_dir."ctlv2_hwc_status.html"));   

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
