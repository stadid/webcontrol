# файл содержащий код для управления регулятором серии VRC700
# страница интерфейса [регулятор]

# поверяем не находимся ли мы в ознакомительном режиме
&check_eval_limitations;

# подключаем модуль проверки дат
use Date::Pcalc qw( Delta_Days check_date );

# подключаем  модуль для кодирования имени файла в методе get
use URI::Escape;

# сначала идет обработка различных действий
# если действие не выбрано то выводим главное меню 

# проверяем права пользователя (все действия на странице только для пользователей с соответствующим уровнем доступа)
if ($permissions_level > 0)
  {
	# выполняем различные действия 
	if ($this_todo eq "saveregulatorparams") ###### сохранение параметроы регулятора в файл ######
	  {
		# проверка перед запуском сохранения не запущен ли процесс и сколько txt файлов в директории
		local $disable_button = "";

		# читаем список файлов из директории куда файлы сохраняются
		my @param_export_files = &read_subfile_names($param_export_files_dir); 

		# количество файлов в директории
		local $number_of_export_files = 0;

		# формируем  список файлов
		local $export_files_list = "";

		# выводим список файлов в цикле
		foreach my $filename (sort @param_export_files)
		  {
			local $file_string = "";
			
			if ($filename =~/\.txt$/)
			  {
				# убираем из названия файла рандомную часть и расширение для показа
				my $show_file_name = $filename;

				$show_file_name =~s /_[A-Za-z0-9]+\.txt$//g;


				# кодируем имя файла для метода get
				my $filename_uri = uri_escape($filename);

				# проверяем есть ли файл-флаг экспорта для данного файла txt
				if (-e $param_export_files_dir.$filename.".export")				
				  {
					# увеличиваем счетчик
					$number_of_export_files += 1;

					# файл есть - надо проверить сколько времени прошло с момента создания (если слишком долго то это глюк и этот файл-флаг надо удалять)  

					# получаем дату и время из файла 
					my (undef,undef, $fyear,$fmonth,$fday,$fhhmm,undef) = split(/_/, $filename);

					# читаем текущий год месяц и день
					my $current_year = (localtime(time))[5] + 1900;
					my $current_month = (localtime(time))[4] + 1;
					my $current_day = (localtime(time))[3];

					# считаем разницу в днях между датой создания файла и текущей датой
					my $daysdiff = Delta_Days($fyear,$fmonth,$fday,$current_year,$current_month,$current_day);					
					
					# если все в пределах одного дня
					if ($daysdiff == 0)
					  {
						# считаем разницу в минутах между текущим временем и временем создания файла
						my $minutes_delta = ((localtime(time))[2]*60 + (localtime(time))[1]*1) - (substr($fhhmm,0,2)*60 + substr($fhhmm,2,2)*1); 
						
						# если время превышено то удаляем файл
						if ($minutes_delta > $max_export_time_in_minutes)
						  {
							unlink ($param_export_files_dir.$filename.".export");
						  }
					  }
	
					# если переходим на следующий день
					if ($daysdiff == 1)
					  {
						# считаем разницу в минутах между текущим временем и временем создания файла						
						my $minutes_delta = (24*60 - (substr($fhhmm,0,2)*60 + substr($fhhmm,2,2)*1)) + ((localtime(time))[2]*60 + (localtime(time))[1]*1);
						
						# если время превышено то удаляем файл
						if ($minutes_delta > $max_export_time_in_minutes)
						  {
							unlink ($param_export_files_dir.$filename.".export");
						  }
					  }

					# если разница больше одного дня то сразу удаляем 
					if ($daysdiff > 1)
					  {
						unlink ($param_export_files_dir.$filename.".export");
					  }
					
					# еще раз проверяем наличие файла-флага - если не удален
					if (-e $param_export_files_dir.$filename.".export")	
					  {
						$disable_button = "disabled";
						$file_string = "<p style='margin-bottom:0.2rem; margin-top:0.2rem;'><input type='checkbox' disabled>&nbsp;&nbsp;$show_file_name - <strong>создается</strong></p>";
					  }
					else # файл флаг удален - выводим "нормальную строку"
					  {
						$file_string = "<p style='margin-bottom:0.2rem; margin-top:0.2rem;'><input type='checkbox' name='$filename' value='delete'>&nbsp;&nbsp;<a href='/cgi-bin/get_exportparams.cgi?file=$filename_uri&rnd=$rnd'>$show_file_name</a></p>\n";
					  }
				  }
				else
				  {
					# удаление файла вместо показа
					if ($this_subaction eq "deletefiles" and $query->param($filename) eq "delete")
					  {
						# удаляем файл
						unlink($param_export_files_dir.$filename);
					  }
					
					# проверка на существование файла после удаления				
					if (-e $param_export_files_dir.$filename)
					  {
						$file_string = "<p style='margin-bottom:0.2rem; margin-top:0.2rem;'><input type='checkbox' name='$filename' value='delete'>&nbsp;&nbsp;<a href='/cgi-bin/get_exportparams.cgi?file=$filename_uri&rnd=$rnd'>$show_file_name</a></p>\n";
					  
						# увеличиваем счетчик
						$number_of_export_files += 1;
					  }
				  }
				# добавляем строку с файлом в список
				$export_files_list = $export_files_list.$file_string;  
			  }
		  }

		# если количесво файлов достигло максимума то тоже выключаем создание нового файла 
		if ($number_of_export_files >= $max_export_param_files)
		  {
			$disable_button = "disabled";
		  }

		# если файлов нет то выводим соответствеющую надпись	
		if ($export_files_list eq "")
			  {
				$export_files_list = "<p>файлы отсутствуют</p>";
			  }

		local $export_started = "";
		
		# собственно запуск кода экспорта если нет запрещающих условий 
		if ($this_subaction eq "runexport" and $disable_button eq "")
		  {
			# запускаем скрипт экспорта и сохранения настроек

			# Tried to do this a while ago and had the same fork/exec problem. 
			# It's possible to fork/exec and have the page load. 
			# Apache waits for the child process to close off its handles before loading. So you just have to close them manually: 

			if (!defined( my $child_pid = fork()))
			  { 
				# выводим сообщение об ошибке
				$export_started = "<p class='errtext'><strong>Ошибка при запуске процедуры экспорта.</strong></p>";
				$action_output = join("",&ssi_include($page_templates_dir."70000_save_params.html"));			

				# если регулятор опознан но лицензия не обнаружена то выводим сообщение об ознакомительной версиии
				if (($lic_activated eq "" or $lic_activated eq "no") and $regulator_identified ne "" and $regulator_identified ne "no")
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

				# отключаемся от MySQL т.к. не выходим в основной скрипт webcontrol
				&sql_disconnect;

				exit;
			  }
			elsif ($child_pid) # основной код выполняется здесь
			  {
				$export_started = "<p class='oktext'><strong>Процедура сохранения запущена.<br>Обновите список файлов.</strong></p>";
				$disable_button = "disabled";
			  }
			else # здесь выполняется fork-нутый код 
			  {
				close(STDOUT);  
				close(STDERR);
				close(STDIN);

				# запускаем код сохранения параметров	
				exec("$webserver_root_dir"."cgi-bin/save_params_to_txt.cgi");
		
				exit;
			  }
		  }
	
		# выводим страницу сохранения параметров
		$action_output = join("",&ssi_include($page_templates_dir."70000_save_params.html"));

	  } 
	elsif ($this_todo eq "managezonemodes") ###### управление ЗОНАЛЬНЫМИ режимами регулятора ######
	  {
		# читаем время и дату регулятора
		local $reg_date = &ebusctl("read -f $regulator_busname Date");
		$reg_date = &return_empty_on_error($reg_date); 
		$reg_date =~ s/\x{0a}//g;

		# проверяем не включен ли один из глобальных режимов регулятора
		local ($global_mode,$mode_end_date) = &check_regulator_global_mode($reg_date); 

		# инициализируем сообщение об ошибке
		local $sfmode_err = "";

		# если просходит изменение зональных режимов
		if ($this_subaction eq "changemodes" and $global_mode eq "none" and $query->param('zonesfmode') =~ /^(0|2|4|5|6)$/)
		  {
			# читаем выбранные значения всех доступных зон + ГВС и заносим их в массив
			
			# массив содержащий зоны для изменения
			my @zones = ();
			
			# инициализируем номер отопительной зоны
			my $zone_number = 1;
			
			# в цикле опрашиваем поля формы  
			while ($zone_number <= 9)
			  {
				# если зона доступна и стоит галочка
				if (&read_regulator_option("z".$zone_number."_present") eq "yes" and $query->param("z".$zone_number) eq "yes")
				  {
					push (@zones,$zone_number);
				  }
				# увеличиваем счетчик
				$zone_number += 1;
	          }
			
			# отдельно обрабатываем ГВС
			if (&read_regulator_option("hotwater_present") eq "yes" and $query->param("hwc") eq "yes")
				  {
					push (@zones,"hwc");
				  }
			
			# количество зон отмеченных галочками
			my $zones_checked = @zones;
			
			# если хоть одна галочка стоит то производим обработку 
			if ($zones_checked > 0 )
			  {
				# обрабатываем специальный случай
				# сначала проверяем режим зоны ГВС - если он = 6 (1x загр накоп) то любые изменения режимов запрещены кроме отмены зонального режима ГВС 
				my $hwc_sfmode = &get_zone_sfmode_number("hwc");
				
				if ($hwc_sfmode == 6 and ($query->param('hwc') ne "yes" or $query->param('zonesfmode') ne "0"))
				  {
					$sfmode_err = "<p class='errtext' style='margin-bottom:3.6rem'><img src='/i/error.svg' height='12' width='12'><span class='errtext'><small>&nbsp;&nbsp;Изменение зональных режимов невозможно при активном режиме <strong>".$zone_sfmode{6}."</strong>. Доступна только отмена cпециальных режимов.</small></p>";
				  }
				else # обработка выбранных зон в цикле
				  {				
					# далее цикл записи режима по всем зонам 
					foreach my $tmp_zome_name (@zones) 
					  {
						# если режим ГВС не 6 или ГВС=6 и производится отмена этого режима то изменяем режим зоны
						#  также нельзя писать режим 6 в зоны отопления
						if(($hwc_sfmode =~ /^(0|1|2|3|4|5)$/ and (($tmp_zome_name ne "hwc" and $query->param('zonesfmode') ne "6") or ($tmp_zome_name eq "hwc" and $query->param('zonesfmode') =~ /^(0|2|4|5|6)$/))) or ($hwc_sfmode == 6 and $query->param('zonesfmode') eq "0"))
						 {
							# изменяем режим
							&set_zone_sfmode($tmp_zome_name, scalar $query->param('zonesfmode'));
						 }
					  }
				  }
				# задержка перед чтением параметров
				sleep(1);
			  }
		  }
		
		# после изменения режимов
		# показ HTML для зональных режимов регулятора

		# инициалиируем html зональных режимов
		local $manage_zonemodes_controls = "";
		
		# если включен глобальный режим то выводим предупреждение
		if ($global_mode =~ /^(off|daysaway|daysathome)$/)
		  { 
			$manage_zonemodes_controls = "<p class='errtext'><img src='/i/error.svg' height='12' width='12'> управление зональными режимами невозможно так как активен один из глобальных специальных режимов работы регулятора</p>";
		  }
		 elsif ($global_mode eq "none") # глобальный режим выключен
		  {
			# инициализируем переменную содержащую строки со статусом активированных зон 
			local $zone_sfmode_lines = "";
			
			# инициализируем номер отопительной зоны
			my $zone_number = 1;
			
			# в цикле формируем html статуса зональных режимов по доступным отопительным зонам 
			while ($zone_number <= 9)
			  {
				# если зона доступна то генерируем html  с ее статусом
				if (&read_regulator_option("z".$zone_number."_present") eq "yes")
				  {
					# добавляем в меню выбранные зоны
					$zone_sfmode_lines = $zone_sfmode_lines.&generate_zone_sfmode_line_html($zone_number);
				  }
				# увеличиваем счетчик
				$zone_number += 1;
	          }

			# если есть приготовление горячей воды то добавляем его статус
			if (&read_regulator_option("hotwater_present") eq "yes")
			  {
				# добавляем статус ГВС
				$zone_sfmode_lines = $zone_sfmode_lines.&generate_zone_sfmode_line_html("hwc");
			  }	
		
			# собираем статус зональных режимов и управляющие элементы
			$manage_zonemodes_controls = join("",&ssi_include($page_templates_dir."70000_managezone_modes_controls.html")); 
		  }
		
		
		# собираем весь html
		$action_output = join("",&ssi_include($page_templates_dir."70000_managezone_modes.html"));
	  }		
	elsif ($this_todo eq "managemodes") ###### управление ГЛОБАЛЬНЫМИ режимами регулятора ######
	  {
		local $daysaway_err_message = "";
		local $daysathome_err_message = "";
		local $off_err_message = "";

		# читаем время и дату регулятора
		local $reg_date = &ebusctl("read -f $regulator_busname Date");
		$reg_date = &return_empty_on_error($reg_date); 
		$reg_date =~ s/\x{0a}//g;

		# проверяем не включен ли один из глобальных режимов регулятора
		local ($global_mode,$mode_end_date) = &check_regulator_global_mode($reg_date); 

		# действие - отмена одного из активированных глобальных режимов
		if ($this_subaction eq "disablemode" and $query->param('modename') =~ /^(off|daysaway|daysathome)$/)
		  {
			# включаем систему (если она выключена)
			if ($global_mode eq "off" and $query->param('modename') eq $global_mode)
			  {
				# выключаем режим "система выкл"
				&disable_global_mode("off");
			  }  
			else # выключаем режимы отсутствие или режим "я дома"
			  {
				&disable_global_mode(scalar $query->param('modename'));
			  }			
							
			# после задержки перечитываем режим
			sleep (1);
		   ($global_mode,$mode_end_date) = &check_regulator_global_mode($reg_date); 
		  }

		# действие - включение одного из глобальных режимов
		if ($this_subaction eq "enablemode" and $query->param('modename') =~ /^(off|daysaway|daysathome)$/ and $global_mode eq "none")
		  {
			# флаг необходимости перечитывания режима
			my $require_reread = 0;

			# если активируем режим "система ВЫКЛ" 
			if ($query->param('modename') eq "off")
			  {
				# флаг показа предупреждения и галочки
				my $show_warning = 0;
				
				# проверяем есть ли запланированные глобальные режимы и если есть хотя бы один и нет подтверждающей галки то выводим предупреждение
				if ($query->param('itakeresponsibility') ne "yes")
				  {
					# читаем начало и конец режима "отсутствие"
					my ($daysaway_mode_start_date, $daysaway_mode_end_date) = &get_mode_start_end_dates("daysaway");
					my $daysaway_scheduled_result = &check_mode_scheduled($daysaway_mode_start_date, $daysaway_mode_end_date, $reg_date);
					
					# проверяем запланирован ли режим 	
					if ($daysaway_scheduled_result eq "no")
					  {
						# далее делаем то же самое для второго режима
										
						# читаем начало и конец режима "я дома"
						my ($daysathome_mode_start_date, $daysathome_mode_end_date) = &get_mode_start_end_dates("daysathome");
						my $daysathome_scheduled_result = &check_mode_scheduled($daysathome_mode_start_date, $daysathome_mode_end_date, $reg_date);
						
						# проверяем запланирован ли режим 	
						if ($daysathome_scheduled_result eq "no")
						  {
							# если оба не запланированы то можно выключать систему
							$require_reread = 1;
						  }
						elsif ($daysathome_scheduled_result eq "yes")
						  {
							$show_warning = 1;
						  }
					  }
				    elsif ($daysaway_scheduled_result eq "yes")
					  {
						$show_warning = 1;
					  }
				  }
				else # пользователь поставил галочку (значит включаем режим в любом случае)
				  {
					$require_reread = 1;
				  }
				
				# если можно активировать режим
				if ($require_reread == 1)
				  {
					# включаем режим
					&ebusctl("write $regulator_busname GlobalSystemOff 1");
				  }
				
				# если нужно показать предупреждение с галочкой
				if ($show_warning == 1)
				  {
					$off_err_message = "<p><input type='checkbox' name='itakeresponsibility' value='yes'>&nbsp;&nbsp;<strong>я принимаю риски</strong><br><img src='/i/error.svg' height='12'><span class='errtext'><small>&nbsp;&nbsp;<strong>В регуляторе обнаружены запланированные глобальные режимы.</strong> Перед выключением системы настоятельно рекомендуется отменить эти режимы. Если Вы хотите выключить систему без отмены запланированных режимов, поставьте галочку.</small></span></p>";
				  }
			  }  

	

			# если активируем режим "планирование дней не дома " 
			if ($query->param('modename') eq "daysaway")
			  {
				# проверяем можем ли мы записать новые даты режима
				my ($err_msg, $write_start_date, $write_end_date) = &check_new_mode_dates_are_suitable("daysaway", scalar $query->param('mode_start_date'), scalar $query->param('mode_end_date'), $reg_date);
				
				if ($err_msg ne "") # ошибка
				  {
					$daysaway_err_message = "<p class='errtext'>".$err_msg."</p>";
				  }  
				else # ошибки нет - можно писать даты (и температуру)
				  {
					# записываем желаемую температуру режима "отсутствие"
					if ($query->param('daysawaytemp') =~/^[0-9]{1,2}(|\.0|\.5)$/)
					  {
						# проверяем диапазон температуры
						if (($query->param('daysawaytemp')*1) <= 30 and ($query->param('daysawaytemp')*1) >= 5)
						  {
							# записываем температуру
							&ebusctl("write $regulator_busname HolidayTemp ".scalar $query->param('daysawaytemp'));
						  }
					  }

					# cобственно запись дат режима 
					&ebusctl("write $regulator_busname HolidayStartPeriod ".$write_start_date);
					&ebusctl("write $regulator_busname HolidayEndPeriod ".$write_end_date);

					# надо перечиатать текущий режим
					$require_reread = 1;
				  }
			  }

		
			# если активируем режим "я дома" 
			if ($query->param('modename') eq "daysathome")
			  {
				# проверяем можем ли мы записать новые даты режима
				my ($err_msg, $write_start_date, $write_end_date) = &check_new_mode_dates_are_suitable("daysathome", scalar $query->param('mode_start_date'), scalar $query->param('mode_end_date'), $reg_date);
				
				if ($err_msg ne "") # ошибка
				  {
					$daysathome_err_message = "<p class='errtext'>".$err_msg."</p>";
				  }  
				else # ошибки нет - можно писать даты 
				  {
					# cобственно запись дат режима 
					&ebusctl("write $regulator_busname BankHolidayStartPeriod ".$write_start_date);
					&ebusctl("write $regulator_busname BankHolidayEndPeriod ".$write_end_date);

					# надо перечиатать текущий режим
					$require_reread = 1;
				  }
			  }
			
			# при изменениях надо перечитать режим 		
			if ($require_reread)
			  {		
				# после задержки перечитываем режим
				sleep (1);
			   ($global_mode,$mode_end_date) = &check_regulator_global_mode($reg_date); 
			  }			
		  }

		# после изменения параметров
		# показ HTML для глобальных режимов регулятора

		# инициализируем сообщение о дате завершения глобального режима (если есть)
		local $mode_message = "";

		# инициалиируем html глобальных режимов
		local $global_modes_html = "";

		# инициализируем сообщение о запланированных режимах
		local $sheduled_mode_message = "";

		# если глобальный режим включен
		if ($global_mode =~ /^(off|daysaway|daysathome)$/)
		  {
			# если есть дата - добавляем
			if ($mode_end_date ne "")
			  {
				my $daysaway_temp="";

				# если режим отсутсвие то читаем еще и температуру режима
				if ($global_mode eq "daysaway")
				  {
					$daysaway_temp = &return_empty_on_error(&ebusctl("read -f $regulator_busname HolidayTemp")); 
				  
					if ($daysaway_temp ne "")
					  {
						$daysaway_temp = "<br>поддерживаемая температура: ".$daysaway_temp."<sup>o</sup>C";
					  }
				  }
				
				# выводим дату завершения
				$mode_message = "<p class='oktext'><strong>активен по $mode_end_date (включительно)$daysaway_temp</strong></p>";
			  }
			
			# в зависимости от глобального режима выводим разный html
			$global_modes_html = join("",&ssi_include($page_templates_dir."70000_mode_".$global_mode."_header.html"));
			
			# добавляем инфо о режиме если есть
			$global_modes_html = $global_modes_html.$mode_message;

			# добавляем управляющие элементы для отключения режима (разные для каждого режима)
			my $button_text ="";
			
			if ($global_mode eq "off")
		      {
				$button_text = "включить систему";
		      }
			else
			  {
				# добавляем подсказку по выключению запланированного режима
				my $sheduled_mode_disble_hint = "<p><small><img src='/i/info.svg' style='vertical-align:middle' height='14' width='14'> для отмены запланированного режима сначала необходимо отменить действие текущего глобального режима, после чего появятся соответствующие элементы управления</small></p>";				
				
				# далее в зависимости от сочетания режимов выводим разный html 
				if ($global_mode eq "daysaway")
				  {
					$button_text = 'выключить режим "отсутствие"';

					# если при этом запланирован режим "я дома" выводим уведомление
					my ($daysathome_mode_start_date, $daysathome_mode_end_date) = &get_mode_start_end_dates("daysathome");

					# проверяем запланированны ли режим "я дома"
					if (&check_mode_scheduled($daysathome_mode_start_date, $daysathome_mode_end_date, $reg_date) eq "yes")
					  {
						# выводим соответствующее сообщение о запланированном режиме
						$sheduled_mode_message = '<h4><strong>Обратите внимание!</strong></h4><p><strong>с '.$daysathome_mode_start_date.' по '.$daysathome_mode_end_date.' (включительно) запланирован специальный режим работы системы: "я&nbsp;дома"</strong></p>'.$sheduled_mode_disble_hint;
					  }
				  }
				elsif ($global_mode eq "daysathome")
				  {
					$button_text ='выключить режим "я дома"';

					# если при этом запланирован режим "отсутствие" выводим уведомление	
					
					# читаем начало и конец режима "отсутствие"
					my ($daysaway_mode_start_date, $daysaway_mode_end_date) = &get_mode_start_end_dates("daysaway");

					# проверяем запланирован ли режим "отсуствие"
					if (&check_mode_scheduled($daysaway_mode_start_date, $daysaway_mode_end_date, $reg_date) eq "yes")
					  {
						# читаем поддерживаемую температуру
						my $daysaway_temp = &return_empty_on_error(&ebusctl("read -f $regulator_busname HolidayTemp")); 
						
						# убираем возврат строки
						$daysaway_temp  =~s /\x{0a}//g;
					  
						if ($daysaway_temp ne "")
						  {
							$daysaway_temp = ". Поддерживаемая температура: ".$daysaway_temp."<sup>o</sup>C";
						  }
						
						# выводим соответствующее сообщение о запланированном режиме
						$sheduled_mode_message = '<h4><strong>Обратите внимание!</strong></h4><p><strong>с '.$daysaway_mode_start_date.' по '.$daysaway_mode_end_date.' (включительно) запланирован специальный режим работы системы: "отсутствие"'.$daysaway_temp."</strong></p>".$sheduled_mode_disble_hint;
					  }
				  }
			  }
			# добавляем кнопку и конец формы
			$global_modes_html = $global_modes_html."<p style='margin-top:0'><input class='button-outline' type='submit' value='".$button_text."'></p><input type='hidden' name='subaction' value='disablemode'></form>".$sheduled_mode_message;

		  }
		 elsif ($global_mode eq "none") # глобальный режим выключен
		  {
			# выводим список всех режимов с параметрами для каждого 
			
			### начинаем с режима "отсутствие" ###
			$global_modes_html = join("",&ssi_include($page_templates_dir."70000_mode_daysaway_header.html"));

			# проверяем даты режима и в зависимости от этого выводим разный html	
			local ($mode_start_date, $mode_end_date) = &get_mode_start_end_dates("daysaway");

			# если нет ошибок чтения дат режима и даты регулятора
			if ($mode_start_date ne "" and $mode_end_date ne "" and $reg_date ne "")
			  {
				# проверяем запланирован ли режим (дата конца позже чем дата начала и дата начала позже текущего времени)
				my $mode_scheduled = &check_mode_scheduled($mode_start_date, $mode_end_date, $reg_date);

				if ($mode_scheduled eq "yes") # режим запланирован
				  {
					# получаем желаемую температуру режима 
					my $daysaway_temp = &return_empty_on_error(&ebusctl("read -f $regulator_busname HolidayTemp")); 
					  
					if ($daysaway_temp ne "")
					  {
						$daysaway_temp = "<br>поддерживаемая температура: ".$daysaway_temp."<sup>o</sup>C";
					  }
					
					# выводим состояние режима
					$global_modes_html = $global_modes_html."<p class='oktext'><strong>запланирован на $mode_start_date - $mode_end_date$daysaway_temp</strong></p>";

					# добавляем кнопку и конец формы
					$global_modes_html = $global_modes_html."<p style='margin-top:0'><input class='button-outline' type='submit' value='отменить режим ".'"отсутствие"'."'></p><input type='hidden' name='subaction' value='disablemode'></form>";
			
				  }
				elsif ($mode_scheduled eq "no") # режим не запланирован
				  {
					# получаем текущую настроеную температуру режима отсутствие для выпадающего списка
					my $daysaway_temp = &return_empty_on_error(&ebusctl("read -f $regulator_busname HolidayTemp"));
					
					# убираем возврат строки
					$daysaway_temp =~s /\x{0a}//g;
					
					# создаем список для выбора температуры режима отсутствие
					local $daysaway_temp_options = &generate_zone_temperature_selection_string_list_html($daysaway_temp); 

					# добавляем поля ввода даты и температуры режима
					$global_modes_html = $global_modes_html.join("",&ssi_include($page_templates_dir."70000_mode_daysaway_controls.html"));
				  }
			  }
			
			# разделитель
			$global_modes_html = $global_modes_html."<hr style='margin-bottom:2rem; margin-top:2rem'>";
			 
			### далее добавляем состояние режима "я дома" ###
			$global_modes_html = $global_modes_html.join("",&ssi_include($page_templates_dir."70000_mode_daysathome_header.html"));

			# проверяем даты режима и в зависимости от этого выводим разный html	
			($mode_start_date, $mode_end_date) = &get_mode_start_end_dates("daysathome");

			# если нет ошибок чтения дат режима и даты регулятора
			if ($mode_start_date ne "" and $mode_end_date ne "" and $reg_date ne "")
			  {
				# проверяем запланирован ли режим (дата конца позже чем дата начала и дата начала позже текущего времени)
				my $mode_scheduled = &check_mode_scheduled($mode_start_date, $mode_end_date, $reg_date);

				if ($mode_scheduled eq "yes") # режим запланирован
				  {
					# выводим состояние режима
					$global_modes_html = $global_modes_html."<p class='oktext'><strong>запланирован на $mode_start_date - $mode_end_date</strong></p>";

					# добавляем кнопку и конец формы
					$global_modes_html = $global_modes_html."<p style='margin-top:0'><input class='button-outline' type='submit' value='отменить режим ".'"я дома"'."'></p><input type='hidden' name='subaction' value='disablemode'></form>";
			
				  }
				elsif ($mode_scheduled eq "no") # режим не запланирован
				  {
					# добавляем поля ввода даты и температуры режима
					$global_modes_html = $global_modes_html.join("",&ssi_include($page_templates_dir."70000_mode_daysathome_controls.html"));
				  }
			  }	 
			
			# разделитель
			$global_modes_html = $global_modes_html."<hr style='margin-bottom:2rem; margin-top:2rem'>";

			### выключение системы ###
			$global_modes_html = $global_modes_html.join("",&ssi_include($page_templates_dir."70000_mode_off_header.html"));
			
			# добавляем кнопку
			$global_modes_html = $global_modes_html."<p style='margin-top:0'><input class='button' type='submit' value='выключить систему'></p><input type='hidden' name='subaction' value='enablemode'></form>";
		  }
		else # ошибка чтения режима
		  {
			 $global_modes_html = "<p class='errtext'>ошибка получения режима работы регулятора</p>";
		  }
		
		# собираем весь html
		$action_output = join("",&ssi_include($page_templates_dir."70000_manage_modes.html"));   
	  }
	elsif ($this_todo eq "managedatetime") ###### управление временем и датой регулятора их синхронизация с программой ######
	  {
		# формируем дату по устройству Webcontrol
		local $webcontrol_date = sprintf("%02d", (localtime(time))[3]).".".sprintf("%02d", ((localtime(time))[4]+1)).".".sprintf("%04d", ((localtime(time))[5]+1900));

		# сообщение об ошибке пустое
		local $err_message="";
		
		# якорь для автоскроллинга к сообщению об ошибке 
		local $error_anchor = ""; 

		# по умолчанию включаем кнопки
		local $disable_buttons = "";

		# изменение даты и времени регулятора
		if ($this_subaction eq "manualset" or $this_subaction eq "autoset")
		  {
			my $new_date = $query->param('newdate');
			my $new_time = $query->param('newtime');
			
			# убираем пробелы
			$new_date =~ s/ +//g;
			$new_time =~ s/ +//g;
			
			if ($this_subaction eq "manualset" and $new_date ne "" and $new_time ne "") 
			  {
				# проверяем формат даты
				if ($new_date =~/^[0-9]{1,2}\.[0-9]{1,2}\.[0-9]{4}$/)
				  {
					my ($day,$month,$year) = split(/\./,$new_date);
			
					if (check_date($year,$month,$day) == 0)
					  {
						$err_message = "неверная дата";
					  }
				  }
				else
				  {
					$err_message = "неверный формат даты";
				  }

				
				# проверяем формат времени
				if ($new_time =~ /^([0-9]{1,2}):([0-9]{1,2})$/)
				  {
					my $this_hour = $1; 
					my $this_min = $2;
					
					if ($this_hour > 23 or $this_min > 59)
					  {
						$err_message = "неверное значение времени";
					  }
					else
					  {
						$new_time = $new_time.":00";  
					  }
				  }
				else
				  {
					$err_message = "неверный формат времени";
				  }
				  
			  }			

			if ($this_subaction eq "autoset")
			  {
				$new_date = $webcontrol_date;
				$new_time = sprintf("%02d", (localtime(time))[2]).":".sprintf("%02d", (localtime(time))[1]).":".sprintf("%02d", (localtime(time))[0]);
			  }


			# записываем время в регулятор
			if (($this_subaction eq "manualset" and $err_message eq "") or $this_subaction eq "autoset")
			  {
				&ebusctl("write $regulator_busname Time ".$new_time);
			  }


			# записываем дату в регулятор
			if (($this_subaction eq "manualset" and $err_message eq "") or $this_subaction eq "autoset")
			  {
				&ebusctl("write $regulator_busname Date ".$new_date);
			  }
		  
			if ($err_message ne "")
			  {
				$error_anchor = "<a name='errmsg'></a>";
			  }
		  }

		
		
		# включение автокоррекции даты и времени
		if ($this_subaction eq "enable_auto_correction")
		  {
			# добавляем в таблицу опцию автокоррекции
			$dbh->do("INSERT INTO regulator (optname,optvalue) SELECT 'datetime_auto_correction_enabled','yes' WHERE NOT EXISTS(SELECT 1 FROM regulator WHERE optname = 'datetime_auto_correction_enabled')");
		  }		
		
		# выключение автокоррекции даты и времени
		if ($this_subaction eq "disable_auto_correction")
		  {
			$dbh->do("DELETE FROM regulator WHERE optname = 'datetime_auto_correction_enabled'");
		  }
		# читаем дату регулятора
		local $reg_date = &ebusctl("read -f $regulator_busname Date");
		$reg_date = &return_empty_on_error($reg_date); 
		$reg_date =~ s/\x{0a}//g;
		
		if ($reg_date eq "")
		  {
			$reg_date = "--.--.----";
		    $disable_buttons = " disabled";
		  }

		# читаем время регулятора
		local $reg_time = &ebusctl("read -f $regulator_busname Time");
		$reg_time = &return_empty_on_error($reg_time); 
		
		if ($reg_time eq "")
		  {
			$reg_time = "--:--:--";
			$disable_buttons = " disabled";
		  }
		
		# формируем время по устройству Webcontrol
		local $webcontrol_time = sprintf("%02d", (localtime(time))[2]).":".sprintf("%02d", (localtime(time))[1]).":".sprintf("%02d", (localtime(time))[0]);
		
		# показываем состояние опции "автокоррекция"
		local $auto_correction_html = "<input type='hidden' name='subaction' value='enable_auto_correction'><input class='button' type='submit' value='включить автокоррекцию'>";
		
		# читаем состоянии опции в таблице регулятор
		if (&read_regulator_option("datetime_auto_correction_enabled") eq "yes")
		  {
			$auto_correction_html = "<input type='hidden' name='subaction' value='disable_auto_correction'><p class='oktext'><strong>автокоррекция даты и времени регулятора включена</strong></p><input class='button button-outline' type='submit' value='выключить автокоррекцию'>";
		  }
		
		# собираем весь html
		$action_output = join("",&ssi_include($page_templates_dir."70000_manage_datetime.html"));   
	  }
	elsif ($this_todo eq "managetimeprog" or $this_todo eq "renamezone") ###### управление временными программами и параметрами и переименовывание зоны отопления ######
	  {

		# читаем время и дату регулятора
		my $reg_date = &return_empty_on_error(&ebusctl("read -f $regulator_busname Date")); 
		$reg_date =~ s/\x{0a}//g;

		# проверяем не включен ли один из глобальных режимов регулятора
		my ($global_mode,undef) = &check_regulator_global_mode($reg_date); 

		if ($global_mode eq "none") # глобальный режим не включен
		  {
			local $zone = $query->url_param('zone');
			
			if ($zone eq "")
			  {
				$zone = $query->param('zone');
			  }

			# сообщение об ошибке пустое
			local $err_message="";

			# кнопка сохранения температуры включена
			local $disable_savetemp="";

			# по умолчанию включаем сохранение окон
			local $disable_savewindows = "";

			# инициализируем переменные для формирования строк выбора времени начала и конца каждого окна
			local $time_selection_html_w1s = "";
			local $time_selection_html_w1e = "";

			local $time_selection_html_w2s = "";
			local $time_selection_html_w2e = "";

			local $time_selection_html_w3s = "";
			local $time_selection_html_w3e = "";
			
			# проверяем есть ли такая зона в конфигурации и запрошенное действие
			if ($zone =~/^[0-9]{1}$/ and (&read_regulator_option("z".$zone."_present") eq "yes") and (($eval_limitation == 1 and (&get_min_zone_number_selected_by_user) == $zone) or $eval_limitation == 0)) ######
			  {
				# проверяем не активен ли sfmode (зональный режим) для данной зоны 
				my $this_sfmode_number = &get_zone_sfmode_number($zone);
				
				# если зональный режим не активен
				if ($this_sfmode_number eq "0")
				{
					# если действие - переименовывание зоны
					if ($this_todo eq "renamezone")
					{
						## если происходит изменение имени зоны ##
						if ($this_subaction eq "setzonename")
						  {
							my $newzonename = $query->param('newzonename');

							# убираем первые и последние пробелы из имени зоны
							$newzonename =~ s/ +$//g;
							$newzonename =~ s/^ +//g; 
							
							# проверяем формат имени зоны				
							if ($newzonename =~ /^[A-Za-z0-9]{1}[A-Za-z0-9 ]{0,9}$/)
							  {
								if (length($newzonename) <= 6)	
								  {
									# пишем короткое имя до 6 символов
									my $result = &ebusctl("write $regulator_busname z".$zone.'Shortname "'.$newzonename.'"');
								  
									if ($result ne "done\x{0a}")
									  {
										$err_message="ошибка при записи имени зоны";
									  }
								  }
								else
								  {
									# пишем два сегмента по 5 символов
									my $result1 = &ebusctl("write $regulator_busname z".$zone.'Name1 "'.substr($newzonename,0,5).'"');
									my $result2 = &ebusctl("write $regulator_busname z".$zone.'Name2 "'.substr($newzonename,5).'"');

									if ($result1 ne "done\x{0a}" or $result2 ne "done\x{0a}")
									  {
										$err_message="ошибка при записи части имени зоны";
									  }
								  }
							  }
							else
							  {
								$err_message="неверный формат имени зоны";
							  }  
						  }

						# читаем имя зоны
						local $current_zone_name = &get_zone_name($zone);
						
						# собираем весь html зоны
						$action_output = join("",&ssi_include($page_templates_dir."70000_rename_zone.html")); 
					}
					else ## если не переименовывание - то значит редактирование параметров зоны ##
					{
						# изменение параметров зоны - сохранение желаемых температуры
						if ($this_subaction eq "savetemp" and $query->param('day_temp') =~/^[0-9]{1,2}(|\.0|\.5)$/ and $query->param('night_temp') =~/^[0-9]{1,2}(|\.0|\.5)$/)
						  {
							# проверяем диапазон дневной температуры
							if (($query->param('day_temp')*1) <= 30 and ($query->param('day_temp')*1) >= 5)
							  {
								# записываем дневную температуру
								&ebusctl("write $regulator_busname z".$zone."DayTemp ".scalar $query->param('day_temp'));
							  }
							
							# проверяем диапазон ночной температуры
							if (($query->param('night_temp')*1) <= 30 and ($query->param('night_temp')*1) >= 5)
							  {
								# записываем ночную температуру
								&ebusctl("write $regulator_busname z".$zone."NightTemp ".scalar $query->param('night_temp'));
							  }
								
							# если при записи происходят ошибки то ничего не выводим т.к. успешное обновление температур заметно по их изменению 
						  }

						# изменение параметров зоны отопления - сохранение временных окон
						if ($this_subaction eq "savetimewindows")
						  {
							# выделено в отдельный код из-за повторяемости
							&save_time_windows_for_zone($zone);
						  }

						# читаем имя зоны
						local $zone_name = &get_zone_name($zone);

						# если имя не пусто - то добавляем скобки 
						if ($zone_name ne "")
						  {
							$zone_name = "<strong>".$zone_name."</strong>";
						  }

						# получаем дневную и ночную температуры для зоны
						my ($this_day_temp,$this_night_temp) = &get_zone_daynight_temp($zone);
						
						# если ошибка при получении температуры то выключаем кнопку сохранения
						if ($this_day_temp eq "" or $this_night_temp eq "")
						  {
							$disable_savetemp = " disabled";
						  }
						
						# формируем выпадающие списки для дневной и ночной температур
						local $day_temp_options = &generate_zone_temperature_selection_string_list_html($this_day_temp);
						local $night_temp_options = &generate_zone_temperature_selection_string_list_html($this_night_temp);

						# создаем выпадающие списки для временных окон
						&generate_timewindows_seletion($zone);

						local $time_windows_html = &show_time_windows_for_zone($zone);

						# собираем весь html зоны
						$action_output = join("",&ssi_include($page_templates_dir."70000_edit_zone.html")); 
					}
				}
				elsif ($this_sfmode_number =~ /^(1|2|3|4|5|6)$/) # включен режим 
				{
					# сообщение о включенном зональном режиме
					$action_output = "<center><p><br>Для даннной зоны<br>включен специальный режим<h4><strong>".$zone_sfmode{$this_sfmode_number}."</strong></h4>Чтобы изменять настройки зоны<br>необходимо сначала отключить специальный режим<br><br><a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managezonemodes&rnd=".$rnd."' class='button' $link_pageloader_js>управление специальными режимами</a></p></center>";
				}
				else
				{
					# сообщение об ошибке чтения зонального режима
					$action_output = "<center><p class='errtext'><br><img src='/i/error.svg' height='12' width='12'> для данной зоны<br>не удалось прочитать текущий специальный режим.<br>Редактирование параметров зоны недоступно.</p></center>";
				}
			  }
			elsif ($zone eq "hwc" and &read_regulator_option("hotwater_present") eq "yes") ######
			  {
				# проверяем не активен ли sfmode (зональный режим) для данной зоны 
				my $this_sfmode_number = &get_zone_sfmode_number("hwc");
				
				# если зональный режим не активен
				if ($this_sfmode_number eq "0")
				{
					# настройка зоны ГВС

					# изменение параметров зоны - сохранение желаемых температуры
					if ($this_subaction eq "savetemp" and $query->param('hwc_temp') =~/^[0-9]{2}(|\.0)$/)
					  {
						# проверяем диапазон температуры
						if (($query->param('hwc_temp')*1) <= 70 and ($query->param('hwc_temp')*1) >= 35)
						  {
							# записываем температуру ГВС
							&ebusctl("write $regulator_busname HwcTempDesired ".scalar $query->param('hwc_temp'));
						  }
							
						# если при записи происходят ошибки то ничего не выводим т.к. успешное обновление температур заметно по их изменению 
					  }

					# изменение параметров ГВС - сохранение временных окон	
					if ($this_subaction eq "savetimewindows")
					  {
						# выделено в отдельный код из-за повторяемости
						&save_time_windows_for_zone($zone);
					  }
			
					# получаем желаемую температуру ГВС
					my $this_hwc_temp = &get_hwc_temp;

					if ($this_hwc_temp eq "")
					  {
						$disable_savetemp=" disabled";
					  }
					
					# формируем выпадающий список для температуры ГВС
					local $hwc_temp_options = &generate_hwc_temperature_selection_string_list_html($this_hwc_temp);

					# формируем визуализацию временных программ для каждого дня недели 
					local $time_windows_html = &show_time_windows_for_zone("hwc");

					# создаем выпадающие списки для временных окон
					&generate_timewindows_seletion("hwc");

					# выводим html настройки приготовления горячей воды
					$action_output = join("",&ssi_include($page_templates_dir."70000_edit_hwc.html")); 
				}
				elsif ($this_sfmode_number =~ /^(1|2|3|4|5|6)$/) # включен режим 
				{
					# сообщение о включенном зональном режиме
					$action_output = "<center><p><br>Для приготовления горячей воды<br>включен специальный режим<h4><strong>".$zone_sfmode{$this_sfmode_number}."</strong></h4>Чтобы изменять настройки<br>необходимо сначала отключить специальный режим<br><br><a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managezonemodes&rnd=".$rnd."' class='button' $link_pageloader_js>управление специальными режимами</a></p></center>";
				}
				else
				{
					# сообщение об ошибке чтения зонального режима
					$action_output = "<center><p class='errtext'><br><img src='/i/error.svg' height='12' width='12'> Для данной зоны<br>не удалось прочитать текущий специальный режим.<br>Редактирование параметров зоны недоступно.</p></center>";
				}
			  }
			elsif ($zone eq "circ" and &read_regulator_option("circulation_present") eq "yes") ######
			  {
				# проверяем не активен ли sfmode (зональный режим) для данной зоны 
				my $this_sfmode_number = &get_zone_sfmode_number("hwc");
				
				# если зональный режим не активен
				if ($this_sfmode_number eq "0")
				{
					# изменение параметров циркуляции - сохранение временных окон	
					if ($this_subaction eq "savetimewindows")
					  {
						# выделено в отдельный код из-за повторяемости
						&save_time_windows_for_zone($zone);
					  }
			
					# формируем визуализацию временных программ для каждого дня недели 
					local $time_windows_html = &show_time_windows_for_zone("circ");

					# создаем выпадающие списки для временных окон
					&generate_timewindows_seletion("circ");

					# выводим HTML настройки зоны циркуляции 
					$action_output = join("",&ssi_include($page_templates_dir."70000_edit_circ.html"));
				}
				elsif ($this_sfmode_number =~ /^(1|2|3|4|5|6)$/) # включен режим 
				{
					# сообщение о включенном зональном режиме
					$action_output = "<center><p><br>Для приготовления горячей воды<br>включен специальный режим<h4><strong>".$zone_sfmode{$this_sfmode_number}."</strong></h4>Чтобы изменять временные окна циркуляции <br>необходимо сначала отключить специальный режим приготовления горячей воды.<br><br><a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managezonemodes&rnd=".$rnd."' class='button' $link_pageloader_js>управление специальными режимами</a></p></center>";
				}
				else
				{
					# сообщение об ошибке чтения зонального режима
					$action_output = "<center><p class='errtext'><br><img src='/i/error.svg' height='12' width='12'> Для зоны ГВС<br>не удалось прочитать текущий специальный режим.<br>Редактирование параметров зоны недоступно.</p></center>";
				}
			  }
			else # нет такой зоны в текущих настройках ######
			  {
				# меню зависит от настроенных опций системы отопления
				local $zone_management_menu_html = &generate_zonemanagement_menu_html;

				# выводим меню
				$action_output = join("",&ssi_include($page_templates_dir."70000_setup_menu.html"));
			  }
		  }
		elsif ($global_mode =~ /^(off|daysaway|daysathome)$/) # включен один из глобальных режимов
		  {
			$action_output = "<center><br><p class='errtext'><img src='/i/error.svg' height='12' width='12'> изменение настроек невозможно так как активен один из глобальных специальных режимов работы регулятора<br><br><a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managemodes&rnd=".$rnd."' class='button' $link_pageloader_js>режимы работы регулятора</a></p></center>";
		  }
		else # ошибка чтения глобального режима
		  {
			$action_output = "<center><p class='errtext'><br><img src='/i/error.svg' height='12' width='12'> не удалось прочитать текущий глобальный режим регулятора.<br>Выполнение действия невозможно.</p></center>";
		  }
	  }
	elsif ($this_todo eq "heatcurveautomation") ###### смена отопительной кривой в зависимости от уличной температуры ######
	  {
		# данная функция только для опытных пользователей! (уровень доступа "специалист")
		if ($permissions_level == 2)
		  {
			# диагностика добавления - пустая
			local $add_conditions_diag = "";
			
			# инициализируем переменные
			my $heat_curve1 = "";
			my $heat_curve2 = "";
			my $heat_curve3 = "";
			my $temp1 = "";
			my $temp2 = "";
			my $hc_nember = "";
			
			# действие - добавление настроек
			if ($this_subaction eq "addconditions")
			  {
				# читаем данные формы
				$heat_curve1 = $query->param('heatcurve1');
				$heat_curve2 = $query->param('heatcurve2');
				$heat_curve3 = $query->param('heatcurve3');
				$temp1 = $query->param('t1');
				$temp2 = $query->param('t2');				
				$hc_nember = $query->param('hcnumber');
							
				if ($hc_nember =~ /^(1|2|3|4|5|6|7|8|9)$/ and $heat_curve1 =~ /^(?:|[0-9]{2,3})$/ and $heat_curve2 =~ /^(?:|[0-9]{2,3})$/ and $heat_curve3 =~ /^(?:|[0-9]{2,3})$/ and $temp1 =~ /^(?:|-?[0-9]{1,2})$/ and $temp2 =~ /^(?:|-?[0-9]{1,2})$/ )
				  {  
					if ((&read_heat_curve_conditions_by_circuit_number($hc_nember))[0] eq "")
					  {
						if ($heat_curve1 eq "" or $heat_curve2 eq "" or $temp1 eq "")
						  {
							$add_conditions_diag = "<p class='errtext'>Ошибка: необходимо задать все обязательные параметры (кривая 1, температура T1, кривая 2)</p>";
						  }
						else
						  {
							if (($temp2 eq "" and $heat_curve3 ne "") or ($temp2 ne "" and $heat_curve3 eq ""))
							  {
								$add_conditions_diag = "<p class='errtext'>Ошибка: необходимо задать все параметры</p>";
							  }
							else
							  {
								if ($temp2 ne "" and ($temp2*1) <= ($temp1*1))
								  {
									$add_conditions_diag = "<p class='errtext'>Ошибка: температура T2 должна быть больше чем температура T1</p>";
								  }
								else
								  {
									# проверяем все значения
									if (($heat_curve1*1) < 10 or ($heat_curve1*1) > 400 or ($heat_curve2*1) < 10 or ($heat_curve2*1) > 400 or ($temp1*1) < -30 or ($temp1*1) > 30 or ($heat_curve3 ne "" and (($heat_curve3*1) < 10 or ($heat_curve3*1) > 400)) or ($temp2 ne "" and (($temp2*1) < -30 or ($temp2*1) > 30)))
									  {
										$add_conditions_diag = "<p class='errtext'>Ошибка: параметры вне допустимого диапазона</p>";
									  }
									else
									  {
										# вместо пустых значений вставляем undef иначе ошибка при записи в БД
										if ($heat_curve3 eq "" and $temp2 eq "")
										  {
											$heat_curve3 = undef;
											$temp2 = undef;
										  }
										
										# можно записывать данные в БД							
										$dbh->do("INSERT INTO heatcurveautomation (circuit_number, curve_1, t1, curve_2, t2, curve_3) SELECT ?, ?, ?, ?, ?, ? WHERE NOT EXISTS (SELECT 1 FROM heatcurveautomation WHERE circuit_number = ?)", undef, $hc_nember, $heat_curve1, $temp1, $heat_curve2, $temp2, $heat_curve3, $hc_nember);
																
										# сбрасываем значения переменных
										$heat_curve1 = "";
										$heat_curve2 = "";
										$heat_curve3 = "";
										$temp1 = "";
										$temp2 = "";
										$hc_nember = "";
									  }									
								  }
							  }
						  }
					  }
					else
					  {
						$add_conditions_diag = "<p class='errtext'>Ошибка: для данного контура настройки уже существуют</p>";
					  }
				  }
				else # не выбран контур
				  {
					$add_conditions_diag = "<p class='errtext'>Ошибка: не выбран контур</p>";
				  }
			  }
			
			
			# удаление настроек для контура
			if ($this_subaction eq "deleteconditions" and $query->url_param('hcnumber') =~/^(1|2|3|4|5|6|7|8|9)$/)
			  {
				# присваиваем значение номера контура для удаления настроек
				my $circuit_to_delete = $query->url_param('hcnumber');
				
				# удаляем настройки из БД
				$dbh->do("DELETE FROM heatcurveautomation WHERE circuit_number = ?", undef, $circuit_to_delete);
				
				# удаляем опцию heatcurveautochangeperiod если после удаления настроек таблица heatcurveautomation становится пустой (нет настроек) что приводит к отключению проверки уличной темппературы и смены кривой
				$dbh->do("DELETE FROM regulator WHERE optname = 'heatcurveautochangeperiod' AND NOT EXISTS (SELECT 1 FROM heatcurveautomation)");
			  }
			
			
			# вывод страницы редактирования
			if (($this_subaction eq "editconditions" and &check_hc_heatcurve_conditions_present(scalar $query->url_param('hcnumber')) == 1) or ($this_subaction eq "saveconditions" and &check_hc_heatcurve_conditions_present(scalar $query->param('hcnumber')) == 1))
			  {
				local $save_conditions_diag = "";
				
				local $this_hcnumber = $query->url_param('hcnumber');
				
				# сохранение настроек из режима редактирования
				if ($this_subaction eq "saveconditions")
				  {
					$this_hcnumber = $query->param('hcnumber');
					
					# читаем данные формы
					my $this_heat_curve1 = $query->param('heatcurve1');
					my $this_heat_curve2 = $query->param('heatcurve2');
					my $this_heat_curve3 = $query->param('heatcurve3');
					my $this_temp1 = $query->param('t1');
					my $this_temp2 = $query->param('t2');

					# проверяем формат всех полей формы (пусто или число нужного формата)
					if ($this_hcnumber =~ /^(1|2|3|4|5|6|7|8|9)$/ and $this_heat_curve1 =~ /^(?:|[0-9]{2,3})$/ and $this_heat_curve2 =~ /^(?:|[0-9]{2,3})$/ and $this_heat_curve3 =~ /^(?:|[0-9]{2,3})$/ and $this_temp1 =~ /^(?:|-?[0-9]{1,2})$/ and $this_temp2 =~ /^(?:|-?[0-9]{1,2})$/)
					  {
						# проводим необходимые проверки
						if ($this_heat_curve1 eq "" or $this_heat_curve2 eq "" or $this_temp1 eq "")
						  {
							$save_conditions_diag = "<p class='errtext'>Ошибка: необходимо задать все обязательные параметры (кривая 1, температура T1, кривая 2)</p>";
						  }
						else
						  {
							if (($this_temp2 eq "" and $this_heat_curve3 ne "") or ($this_temp2 ne "" and $this_heat_curve3 eq ""))
							  {
								$save_conditions_diag = "<p class='errtext'>Ошибка: необходимо задать все параметры</p>";
							  }
							else
							  {
								if ($this_temp2 ne "" and ($this_temp2*1) <= ($this_temp1*1))
								  {
									$save_conditions_diag = "<p class='errtext'>Ошибка: температура T2 должна быть больше чем температура T1</p>";
								  }
								else
								  {
									# проверяем все значения
									if (($this_heat_curve1*1) < 10 or ($this_heat_curve1*1) > 400 or ($this_heat_curve2*1) < 10 or ($this_heat_curve2*1) > 400 or ($this_temp1*1) < -30 or ($this_temp1*1) > 30 or ($this_heat_curve3 ne "" and (($this_heat_curve3*1) < 10 or ($this_heat_curve3*1) > 400)) or ($this_temp2 ne "" and (($this_temp2*1) < -30 or ($this_temp2*1) > 30)))
									  {
										$save_conditions_diag = "<p class='errtext'>Ошибка: параметры вне допустимого диапазона</p>";
									  }
									else
									  {
										# вместо пустых значений вставляем undef иначе ошибка при записи в БД
										if ($this_heat_curve3 eq "" and $this_temp2 eq "")
										  {
											$this_heat_curve3 = undef;
											$this_temp2 = undef;
										  }
										
										# обновляем данные в БД
										$dbh->do("UPDATE heatcurveautomation SET curve_1 = ?, t1 = ?, curve_2 = ?, t2 = ?, curve_3 = ? WHERE circuit_number = ?", undef, $this_heat_curve1, $this_temp1, $this_heat_curve2, $this_temp2, $this_heat_curve3, $this_hcnumber);
									  }									
								  }
							  }
						  }
					  }
					else
					  {
						$save_conditions_diag = "<p class='errtext'>Ошибка: неверные входные параметры</p>";
					  }
				  }
				
				# читаем настройки из БД
				my ($this_heatcurve1, $this_t1, $this_heatcurve2, $this_t2, $this_heatcurve3) = &read_heat_curve_conditions_by_circuit_number($this_hcnumber);

				# формируем выпадающий список наружней температуры
				local $outside_temp_1_selection = &generate_outside_temp_selection_html($this_t1,1);
				local $outside_temp_2_selection = &generate_outside_temp_selection_html($this_t2,1);
				
				# формируем выпадающий список значенией отопительной кривой
				local $heat_curve_1_selection = &generate_heat_curve_selection_html($this_heatcurve1,1);
				local $heat_curve_2_selection = &generate_heat_curve_selection_html($this_heatcurve2,1);			
				local $heat_curve_3_selection = &generate_heat_curve_selection_html($this_heatcurve3,1);
				
				# формируем страницу для настроек условий смены кривой для выбранного контура
				$action_output = join("",&ssi_include($page_templates_dir."regulator_heatcurve_automation_editconditions.html")); 
			  }
			else
			  {
				# вывод основной страницы со списком условий
				
				# флаг блокировки настроек - по умолчанию настройки включены
				local $disable_func_controls = "";
								
				# формируем выпадающий список наружней температуры
				local $outside_temp_1_selection = &generate_outside_temp_selection_html($temp1);
				local $outside_temp_2_selection = &generate_outside_temp_selection_html($temp2);
				
				# формируем выпадающий список значенией отопительной кривой
				local $heat_curve_1_selection = &generate_heat_curve_selection_html($heat_curve1);
				local $heat_curve_2_selection = &generate_heat_curve_selection_html($heat_curve2);			
				local $heat_curve_3_selection = &generate_heat_curve_selection_html($heat_curve3);

				# список настроенных контуров
				my $hc_set_list = "";
				
				# инициализируем переменную содержащую html строк условий
				local $condition_strings_html = "";
				
				# счетчик конутров
				local $hc_cnt = 1;
				
				# выводим строки с условиями 
				while ($hc_cnt <= 9)
				  {
					local ($this_heatcurve1, $this_t1, $this_heatcurve2, $this_t2, $this_heatcurve3) = &read_heat_curve_conditions_by_circuit_number($hc_cnt);
					
					# текущее значение отопительной кривой
					local $this_hc = "--";
						
					# читаем отопительную кривую только если есть значения первых трех параметров
					if ($this_heatcurve1 ne "" and $this_t1 ne "" and $this_heatcurve2 ne "")
					  {
						# читаем текущее значение кривой
						my $current_heatcurve = &return_empty_on_error(&ebusctl("read -f $regulator_busname Hc".$hc_cnt."HeatCurve"));
						
						# убираем возврат строки
						$current_heatcurve =~s /\x{0a}//g;
						
						# если значение не пустое то заменяем --
						if ($current_heatcurve ne "")
						  {
							$this_hc = $current_heatcurve;
						  }
					  					
						# реальные значения кривой получаются делением на 100 (храним их как integer)
						$this_heatcurve1 = $this_heatcurve1/100;
						$this_heatcurve2 = $this_heatcurve2/100;
					  }

					# показ разного html
					if ($this_heatcurve1 ne "" and $this_t1 ne "" and $this_heatcurve2 ne "" and $this_t2 ne "" and $this_heatcurve3 ne "")
					  {
						$this_heatcurve3 = $this_heatcurve3/100;
						$condition_strings_html = $condition_strings_html.join("",&ssi_include($page_templates_dir."regulator_heatcurve_automation_string5p.html"));
						$hc_set_list = $hc_set_list."$hc_cnt";
					  }
					elsif ($this_heatcurve1 ne "" and $this_t1 ne "" and $this_heatcurve2 ne "" and $this_t2 eq "" and $this_heatcurve3 eq "")
					  {
						$condition_strings_html = $condition_strings_html.join("",&ssi_include($page_templates_dir."regulator_heatcurve_automation_string3p.html"));
						$hc_set_list = $hc_set_list."$hc_cnt";
					  }
					
					# увеличиваем счетчик контуров
					$hc_cnt+=1;
				  }
				
				# если нет настроек
				if ($condition_strings_html eq "")
				  {
					$condition_strings_html = "<hr style='margin-bottom:2rem; margin-top:2rem'><p><strong>условия отсутсвуют</strong></p>";
					$disable_func_controls = " disabled";
				  }
				elsif ($this_subaction eq "setrunperiod" and $query->param('runperiod') =~/^(|1|2|3|4|6)$/)
				  {
					# записываем текущее значение периода проверки в ДБ
					$dbh->do("INSERT OR REPLACE INTO regulator (optname, optvalue) VALUES ('heatcurveautochangeperiod', ?)", undef, scalar $query->param('runperiod'));
				  }
				
				# формируем список доступных настроек периодов проверки и выделяем текущее значение
				local $run_period_options = &generate_run_period_options_html(&read_regulator_option("heatcurveautochangeperiod"));
				
				# выводим выпадающий список контуров (вторым параметром передаем список настроенных контуров)
				local $hc_number_selection = &generate_hc_number_selection_html($hc_nember, $hc_set_list);
				
				# формируем страницу для управления отопительной кривой
				$action_output = join("",&ssi_include($page_templates_dir."regulator_heatcurve_automation.html")); 
			  }
		  }
		else # нет прав на выполнение
		  {
			$action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
		  }
	  }
	elsif ($this_todo eq "maintenencenotification") ###### управление уведомлением о техобслуживании ######
	  {
		# данная функция только для опытных пользователей! (уровень доступа "специалист")
		if ($permissions_level == 2)
		  {
			# сообщение об ошибке пустое
			local $err_message="";
			
			# якорь для автоскроллинга к сообщению об ошибке 
			local $error_anchor = ""; 

			# по умолчанию включаем кнопки
			local $disable_buttons = "";

			# изменение даты техобслуживания
			if ($this_subaction eq "setmaintenencedate")
			  {
				my $new_date = $query->param('newdate');
				
				# убираем пробелы
				$new_date =~ s/ +//g;
								
				if ($new_date ne "") 
				  {
					# проверяем формат даты
					if ($new_date =~/^[0-9]{1,2}\.[0-9]{1,2}\.[0-9]{4}$/)
					  {
						my ($day,$month,$year) = split(/\./,$new_date);
				
						if (check_date($year,$month,$day) == 0)
						  {
							$err_message = "неверная дата";
						  }
					  }
					else
					  {
						$err_message = "неверный формат даты";
					  }
				  }			

				# записываем дату техобслуживания в регулятор
				if ($err_message eq "")
				  {
					&ebusctl("write $regulator_busname MaintenanceDate ".$new_date);
					
					# задержка
					sleep(1);
				  }
				else
				  {
					$error_anchor = "<a name='errmsg'></a>";
				  }
			  }
			
			# установка времени отправки напоминания или отключение напоминания
			if ($this_subaction eq "setnotifytime")
			  {
				my $new_time = $query->param('timetonotify');
				
				if ($new_time =~/^[0-9]{1,2}$/ and ($new_time*1) < 24)
				  {
					# добавляем / изменяем в таблице время для отправки сообщения
					$dbh->do("INSERT OR REPLACE INTO regulator (optname,optvalue) VALUES ('maintenancehrnotification',?)", undef, ($new_time*1));
				  }
				
				# если пусто то выключаем отпраку сообщения
				if ($new_time eq "")
				  {
					$dbh->do("DELETE FROM regulator WHERE optname = 'maintenancehrnotification'");
				  }			
			  }		
			
			
			# читаем дату техобслуживания 
			local $maintenence_date = &ebusctl("read -f $regulator_busname MaintenanceDate");
			$maintenence_date = &return_empty_on_error($maintenence_date); 
			
			if ($maintenence_date eq "")
			  {
				$maintenence_date = "--.--.----";
				$disable_buttons = " disabled";
			  }

			
			local $maintenance_flag = "";
			
			# читаем флаг техобслуживания 
			my $maintenance_due = &return_empty_on_error(&ebusctl("read -f -n $regulator_busname MaintenanceDue"));

			# убираем знак возврата строки
			chomp($maintenance_due);
			
			# если уведомление активно то выводим соотвествующее сообщение
			if ($maintenance_due eq "1")
			  {
				$maintenance_flag = "<p class='errtext'><img src='/i/maintenance.svg' style='vertical-align:middle' height='16' width='16'> <strong>на регуляторе выводится уведомление о ТО</strong></p>";
			  }

			local $notification_warning = "";

			my $send_hour = &read_regulator_option("maintenancehrnotification");


			if ($send_hour =~/^[0-9]{1,2}$/)
			  {
				# добавляем предупреждение о невозможности работы этой функции если взаимодействие через телеграм выключено 
				if (&read_notifications_option("notifications_enabled") ne "yes")
				  {
					$notification_warning = $notification_warning."<p class='errtext'><small><img src='/i/infoor.svg' style='vertical-align:middle' height='14' width='14'> <strong>уведомления через Telegram не будут отправляться, т.к. взаимодействие через Telegram <a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=notifications&rnd=$rnd'>выключено</a></strong></small></p>";
				  }
				
				# добавляем предупреждение о недоступности NTFY, если галочка установлена, но взаимодействие с NTFY выключено
				if (&read_notifications_option("ntfy_interaction_enabled") ne "yes")
				  {
					$notification_warning = $notification_warning."<p class='errtext'><small><img src='/i/infoor.svg' style='vertical-align:middle' height='14' width='14'> <strong>уведомления через NTFY сервис не будут отправляться, т.к. взаимодействие через NTFY <a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=ntfy&rnd=$rnd'>выключено</a></strong></small></p>";
				  }
			  }
			
			# форируем выпадающий список времени в часах для отправки уведомления
			local $notify_time_options = &generate_time_hr_selection_html($send_hour);

			# собираем весь html
			$action_output = join("",&ssi_include($page_templates_dir."70000_manage_maintenencenotification.html"));   
		  }
		else # нет прав на выполнение
		  {
			$action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
		  }
	  }
	else #### действий нет - показываем основное меню раздела ####
	  {
		# меню зависит от настроенных опций системы отопления
        local $zone_management_menu_html = &generate_zonemanagement_menu_html;

		# выводим меню
		$action_output = join("",&ssi_include($page_templates_dir."70000_setup_menu.html"));
	  }
  }
else # нет прав на выполнение
  {
	$action_output = join("",&ssi_include($page_templates_dir."permission_denied.html")); 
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

# функция создает html ссылки на редактирования временных программ и параметров зоны
# получает номер зоны, в случае ошибки ничего не возвращает 

sub generate_zone_link_html {

# чтение входных параметров
my $this_zone_number = @_[0]*1;

my $zone_link_html = "";

# проверяем включена ли зона в настройках программы (зона 1 всегдв ключена)
if (&read_regulator_option("z".$this_zone_number."_present") eq "yes")
  {
	# читаем имя зоны
    my $zone_name = &get_zone_name($this_zone_number);
	
	if ($zone_name ne "")
	  {
		$zone_name = " (".$zone_name.")";
	  }

	# если мы в ознакомительном режиме и выбрана первая настроенная зона или мы в полнофункциональном режиме
	if (($eval_limitation == 1 and (&get_min_zone_number_selected_by_user) == $this_zone_number) or $eval_limitation == 0)
	  {
		$zone_link_html = "<a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managetimeprog&zone=".$this_zone_number."&rnd=".$rnd."' $link_pageloader_js><strong>Отопительная зона ".$this_zone_number.$zone_name."</strong></a><p>Установка желаемых температур, настройка временных окон, смена имени зоны.</p>";
	  }
	else
	  {
		$zone_link_html = "<a href=".'"'."javascript:alert('В ознакомительной версии возможно управление только одной зоной.');".'"'."><strong>Отопительная зона ".$this_zone_number.$zone_name."</strong></a><p>Установка желаемых температур, настройка временных окон, смена имени зоны.</p>";
	  }
  }
  
return $zone_link_html;

}

# --------------------------------------------------------------------------------

# функция создает html код меню доступных зон отопления и приготовления ГВС
# никаких параметров не получает  

sub generate_zonemanagement_menu_html {

# меню зависит от настроенных опций системы отопления
my $zone_management_html = ""; # зона 1 всегда есть

# счетчик номера зоны
my $zone_cnt = 1;
while ($zone_cnt <= 9)
  {
	# если зона включена в настройках
	if (&read_regulator_option("z".$zone_cnt."_present") eq "yes")
	  {
		# добавляем в меню выбранные зоны
		$zone_management_html = $zone_management_html.&generate_zone_link_html($zone_cnt);
	  }
	
	# увеличиваем счетчик
	$zone_cnt +=1;
  }

# далее проверяем есть ли приготовление горячей воды и циркуляция 
if (&read_regulator_option("hotwater_present") eq "yes")
  {
	# добавляем ссылку на горячую воду
	$zone_management_html = $zone_management_html."<a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managetimeprog&zone=hwc&rnd=".$rnd."' $link_pageloader_js><strong>Приготовление горячей воды</strong></a><p>Настройка желаемой температуры горячей воды и графика ее нагрева.</p>";
  
	# добавляем ссылку на циркуляцию (только если есть горячая вода)
	if (&read_regulator_option("circulation_present") eq "yes")
	  {
		# добавляем ссылку на циркуляцию
		$zone_management_html = $zone_management_html."<a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managetimeprog&zone=circ&rnd=".$rnd."' $link_pageloader_js><strong>Циркуляция ГВС</strong></a><p>Настройка графика включения циркуляционного насоса ГВС.</p>";
	  }
  }

return $zone_management_html;

}

# --------------------------------------------------------------------------------

# повторяющийся код инициализации выпадающих списков выделен в отдельную функцию
# получает на входе тип зоны, внутри себя читает форму get чтобы понят не запрошено ли редактирование временных окон дня

sub generate_timewindows_seletion {

# номер отопительной зоны или ее тип
my $this_zone_type = @_[0];

# если в режиме редактирования то читаем тайм-слоты редактируемого дня

if ($query->url_param('day') =~/^(1|2|3|4|5|6|7)$/)
  {
	# получаем тайм-слоты для дня
	
	# получаем время начала и окончания каждого временного окна
	my @this_time_windows_data = split(/;/,&get_time_windows($this_zone_type, $query->url_param('day')));

	# если номер начала и конца временного окна 144 (24:00) то выводим для этого окна пустые значения выпадающего списка
	for (my $count = 0; $count <= 4; $count+=2)
	  {
		if (&hr_min_to_timeslot($this_time_windows_data[$count]) == 144 and &hr_min_to_timeslot($this_time_windows_data[($count+1)]) == 144)
		  {
			$this_time_windows_data[$count] = "";
			$this_time_windows_data[($count+1)] = "";
		  }
	  }
	
	# формируем строки для выбора времени и передаем слоты выбранного дня (слоты конвертируются из времени)
	$time_selection_html_w1s = &generate_time_selection_list_html(&hr_min_to_timeslot($this_time_windows_data[0]));
	$time_selection_html_w1e = &generate_time_selection_list_html(&hr_min_to_timeslot($this_time_windows_data[1]));

	$time_selection_html_w2s = &generate_time_selection_list_html(&hr_min_to_timeslot($this_time_windows_data[2]));
	$time_selection_html_w2e = &generate_time_selection_list_html(&hr_min_to_timeslot($this_time_windows_data[3]));

	$time_selection_html_w3s = &generate_time_selection_list_html(&hr_min_to_timeslot($this_time_windows_data[4]));
	$time_selection_html_w3e = &generate_time_selection_list_html(&hr_min_to_timeslot($this_time_windows_data[5]));
  }
else
  {
	# формируем строки для выбора времени и передаем текущий выбор (чтобы не сбрасывались в случае ошибки)
	$time_selection_html_w1s = &generate_time_selection_list_html(scalar $query->param("timeslot1_start"));
	$time_selection_html_w1e = &generate_time_selection_list_html(scalar $query->param("timeslot1_end"));

	$time_selection_html_w2s = &generate_time_selection_list_html(scalar $query->param("timeslot2_start"));
	$time_selection_html_w2e = &generate_time_selection_list_html(scalar $query->param("timeslot2_end"));

	$time_selection_html_w3s = &generate_time_selection_list_html(scalar $query->param("timeslot3_start"));
	$time_selection_html_w3e = &generate_time_selection_list_html(scalar $query->param("timeslot3_end"));
  }	
return;

}

# --------------------------------------------------------------------------------

# функция преобразует время в формате чч:мм в номер таймслота
# получает валидное значение времени.

sub hr_min_to_timeslot {

# чтение входных параметров
my $this_time = @_[0];

if ($this_time eq "")
  { 
	return "";
  }

my ($hour,$min) = split(/:/,$this_time);

my $timeslot = ($hour*6)+int($min/10);

return $timeslot;

}

# --------------------------------------------------------------------------------

# функция преобразует номер таймслота в формат чч:мм  
# получает валидное значение таймслота.

sub timeslot_to_hr_min {

# чтение входных параметров
my $this_timeslot = @_[0]*1;

my $hr = int($this_timeslot/6);
my $min = ($this_timeslot - ($hr*6))*10;

my $result = sprintf("%02d",$hr).":".sprintf("%02d",$min);

return $result;

}

# --------------------------------------------------------------------------------

# функция производит запись временных окон (повторяющийся код), ничего не возвращает   
# получает либо номер зоны, либо "hwc" либо "circ"

sub save_time_windows_for_zone {

# чтение входных параметров
my $this_zone_type = @_[0];

my $regulator_zone_name = "";

# массив для вывода записанных временных окон 
my @saved_timeslots = ();

# в зависимости от зоны записываем в разные переменные регулятора
if ($this_zone_type =~/^[0-9]{1}$/)
  {
	$regulator_zone_name = "z".$this_zone_type."Timer.";
  }
elsif ($this_zone_type eq "hwc")
  {
	$regulator_zone_name = "hwcTimer.";
  }
elsif ($this_zone_type eq "circ")
  {
	$regulator_zone_name = "ccTimer.";
  }

# инициализируем шаблон для записи строки временных окон для дня
my $generate_timeslots_string = "";

# если все окна выставлены в 144 (24:00) то создаем спец строку для удалния всех окон дня
if ($query->param("timeslot1_start") eq "144" and $query->param("timeslot1_end") eq "144" and $query->param("timeslot2_start") eq "144" and $query->param("timeslot2_end") eq "144" and $query->param("timeslot3_start") eq "144" and $query->param("timeslot3_end") eq "144")
  {
	# формируем спецстроку для удаления всех временных окон дня
	$generate_timeslots_string = "24:00;24:00;24:00;24:00;24:00;24:00";
	
	# добавляем временное окно в массив
	push(@saved_timeslots, "пустое временное окно");
	push(@saved_timeslots, "пустое временное окно");
	push(@saved_timeslots, "пустое временное окно");
  }
else
  {
	# проверяем все окна на формат и если соответствует то добавляем в хэши
	my $window_cnt = 1;
	my $found_valid_windows = 0;	

	my %timeslot_start;
	my %timeslot_end;
	my %timeslot_number;
	
	while ($window_cnt <=3)
	  {
		# начало и конец окна валидные цифры
		if ($query->param("timeslot".$window_cnt."_start") =~/^[0-9]{1,3}$/ and $query->param("timeslot".$window_cnt."_end") =~/^[0-9]{1,3}$/ and ($query->param("timeslot".$window_cnt."_start")*1) <= 144 and ($query->param("timeslot".$window_cnt."_end")*1) <= 144 )
		  {
			if (($query->param("timeslot".$window_cnt."_start")*1 - $query->param("timeslot".$window_cnt."_end")*1) >= 0)
			  {
				$err_message="<p class='errtext'>Время конца равно или раньше времени начала во временном окне $window_cnt</p>";
				last;
			  }

			if (($query->param("timeslot".$window_cnt."_end")*1 - $query->param("timeslot".$window_cnt."_start")*1) > 0)
			  {
				# если мы нашли потенциально правильные окна, то добавляем их в хэш
				$timeslot_start{$found_valid_windows} = $query->param("timeslot".$window_cnt."_start");
				$timeslot_end{$found_valid_windows} = $query->param("timeslot".$window_cnt."_end");
				
				# сохраняем номер таймслота для вывода в случае ошибки
				$timeslot_number{$found_valid_windows} = $window_cnt;
				
				# увеличиваем счетчик найденных окон
				$found_valid_windows += 1;	
			  }
		  }
		else # если только одно из значений не валиное то ошибка 
		  {
			if ($query->param("timeslot".$window_cnt."_start") =~/^[0-9]{1,3}$/ or $query->param("timeslot".$window_cnt."_end") =~/^[0-9]{1,3}$/)
			  {
				$err_message="<p class='errtext'>Пустое значение во временном окне $window_cnt</p>";
				last;
			  }
		  
		  }
							  
		# увеличиваем счетчик окон
		$window_cnt += 1;
	  }
	
	# если найдены потенциально правильные окна и нет ошибок то сортируем их по времени начала окна и проверяем их на пересечение
	if ($found_valid_windows > 0 and $err_message eq "")
	  {
		# флаг пересечения или совпадения временных окон
		my $overlap_or_match = 0;
		
		my $previous_timeslot_start = 0;
		my $previous_timeslot_end = 0;
		my $previous_timeslot_number = "";

		# первый разделитель значений в строке пустой (т.к. он перед первым элементом)
		my $separator = ""; 

		# поскольку временные окна не пересекаются то сортируем их порядок по началу каждого окна (по значениям хэша %window_start_timeslot) 
		foreach my $key ( sort { $timeslot_start{$a} <=> $timeslot_start{$b} } keys %timeslot_start)
		  {

			if ($timeslot_start{$key}*1 - $previous_timeslot_end < 0)
			  {
				$err_message="<p class='errtext'>Временные окна ".$previous_timeslot_number." и ".$timeslot_number{$key}." не должны пересекаться!</p>";
				$overlap_or_match = 1;
				
				last;
			  }
				
			$previous_timeslot_start = $timeslot_start{$key}*1;
			$previous_timeslot_end = $timeslot_end{$key}*1;
			$previous_timeslot_number = $timeslot_number{$key};
			
			#добавляем окно в строку расписания для дня		
			$generate_timeslots_string = $generate_timeslots_string.$separator.&timeslot_to_hr_min($previous_timeslot_start).";".&timeslot_to_hr_min($previous_timeslot_end);
			
			# добавляем временное окно в массив
			push(@saved_timeslots, &timeslot_to_hr_min($previous_timeslot_start)." - ".&timeslot_to_hr_min($previous_timeslot_end));
			
			# добавляем разделитель перед вторым и последующими элементами строки
			$separator = ";";
		  }

		# проверяем флаг совпадения временных окон
		if ($overlap_or_match == 0)
		  {
			# счетчик уже сформированых окон
			my $current_cnt = $found_valid_windows;
			
			# выводим валидные интервалы, а на отсутствующие интервалы ставим 24:00;24:00 чтобы их очистить
			while ($current_cnt < 3)
			  {
				$generate_timeslots_string = $generate_timeslots_string.";24:00;24:00";
				
				# добавляем временное окно в массив
				push(@saved_timeslots, "пустое временное окно");
				
				$current_cnt += 1;
			  }
		  }
		else
		  {
			# если перекрытие окон то делаем строку с параметрами для записи пустой т.е. запрещаем запись
			$generate_timeslots_string = "";	
		  }
	  }
  }

# если сформированная строка окон не пустая то пишем в цикле окна
if ($generate_timeslots_string ne "")
  {
	# начинаем с понедельника
	my $day_of_week = 1;
	
	# инициализируем строку обработанных дней
	my $processed_days = "";

	# пустой разделитель для первой строки
	my $separator = "";

	# цикл по дням недели
	while ($day_of_week < 8)
	  {
		# если установлена галочка
		if ($query->param("day_".$day_of_week) eq "yes")
		  {
			my $result = &ebusctl("write $regulator_busname ".$regulator_zone_name.$weekdays{$day_of_week}.' "'.$generate_timeslots_string.'"');
		
			# если успешно записано
			if ($result eq "done\x{0a}")
			  {
				# если успешно то добавляем день недели в список обработанных дней
				$processed_days = $processed_days.$separator." <strong>".$rusweekdaysshort{$day_of_week}."</strong>";
				
				# для вторых и всех последующих дней ставим перед ними запятую
				$separator = ",";
			  }
		  }
		
		# увеличиваем счетчик дней
		$day_of_week += 1 ;
	  }
	
	# успешная запись временных окон хотя бы в один день недели
	if ($processed_days ne "")
	  {
		$err_message="<p class='oktext'>настройки успешно сохранены<br>дни недели: $processed_days";

		my $timeslot_num = 1;
		
		foreach my $show_timeslot (@saved_timeslots)
		  {
			$err_message = $err_message."<br><strong>ОКНО $timeslot_num: </strong>".$show_timeslot;
			$timeslot_num += 1;
		  }
		
		$err_message = $err_message."</p>";
	  }
  }

return;

}

# --------------------------------------------------------------------------------

# функция возвращает HTML для выпадающих списков времени начала и окончания каждого временного окон а также выводит визуализацию временных окон по дням недели (повторяющийся код)   
# получает либо номер зоны, либо "hwc" либо "circ", возвращет HTML зоны

sub show_time_windows_for_zone {

# чтение входных параметров
my $this_zone_type = @_[0];

my $no_timewindows_day_msg = "";

# в зависимости от зоны генерируем разный HTML
if ($this_zone_type =~/^[0-9]{1}$/)
  {
	$no_timewindows_day_msg = '&nbsp;&nbsp;&nbsp;<strong>нет отопительных окон с температурой "ДЕНЬ"</strong></small><br>'; 
  }
elsif ($this_zone_type eq "hwc")
  {
	$no_timewindows_day_msg = '&nbsp;&nbsp;&nbsp;<strong>горячая вода выключена весь день</strong></small><br>';
  }
elsif ($this_zone_type eq "circ")
  {
	$no_timewindows_day_msg = '&nbsp;&nbsp;&nbsp;<strong>циркуляция выключена весь день</strong></small><br>';
  }

my $this_time_windows_html = "";

# начинаем с понедельника
my $week_of_day = 1;

# читаем временные окна для выбранной зоны для каждого дня недели
while ($week_of_day < 8)
  {
	my @time_windows_data =  split(/;/,&get_time_windows($this_zone_type, $week_of_day));

    my $this_checked = "";
	
	# если редактируем текущий день то выставляем для него галочку
	if ($query->url_param('day') eq $week_of_day)
	  {
		$this_checked = "checked";
	  }
	
	my $timeline_html = '<input type="checkbox" name="day_'.$week_of_day.'" value="yes" '.$this_checked.'>&nbsp;&nbsp;<strong><a href="/cgi-bin/webcontrol.cgi?exec=regulator&todo=managetimeprog&zone='.$this_zone_type.'&day='.$week_of_day.'&rnd='.$rnd.'" '.$link_pageloader_js.'>'.$rusweekdays{$week_of_day}.'</a></strong><br>';
	my $undertimeline_html = "";

	# обрабатываем полученные данные
	if ($time_windows_data[0] eq "" and $time_windows_data[1] eq "") # если ошибка при чтении временного окна
	  {
		$timeline_html = "<p class='errtext'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ошибка чтения временных окон $rusweekdaysshort{$week_of_day}</p>";
		
		# выключаем кнопку схранения временных окон
		$disable_savewindows =" disabled";
	  }
	else # получены корректные данные
	  {
		# начинаем формирование html кода временной линейки и подписи к ней
		$timeline_html = $timeline_html."<small><strong><nobr>0 ч. ";
		$undertimeline_html = "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;";

		# сначала убираем пустые окна и окна где время начала совпадает с концом 
        my $timeslot_pos = 0;
		
		# счетчик непустых временных окон
        my $found_non_empty_timewindows_cnt = 0;
		
		my %window_start;
		my %window_end;
		my %window_start_timeslot;

		# цикл по парам значений временного окна
		while ($timeslot_pos <= 4)
		  {
			# если есть валидный интервал 00-24 мы тогда игнорируем все другие временные окна (в представлении регулятора значение -:- эквивалентно 24:00 - заменяется в функции чтения временных окон)
			if ($time_windows_data[$timeslot_pos] eq "00:00" and $time_windows_data[($timeslot_pos+1)] eq "24:00")
			  {
				# сбрасываем все другие временные окна (обнуляем хэши)
				%window_start = ();
				%window_end = ();
				%window_start_timeslot = ();
				
				# заполняем хэши найденных окон и сразу преобразуем время в таймслот
				$window_start{0} = "00:00";
				$window_end{0} = "24:00";
				
				$window_start_timeslot{0} = 0;
				$found_non_empty_timewindows_cnt = 1;
				
				last;
			  }
			elsif ($time_windows_data[$timeslot_pos] ne $time_windows_data[($timeslot_pos+1)]) # если начало и конец временного окна разные то заносим их в соответствующие хэши
			  {
				$window_start{$found_non_empty_timewindows_cnt} = $time_windows_data[$timeslot_pos];
				$window_end{$found_non_empty_timewindows_cnt} = $time_windows_data[($timeslot_pos+1)];
			  
				$window_start_timeslot{$found_non_empty_timewindows_cnt} = &hr_min_to_timeslot($time_windows_data[$timeslot_pos]);
			  
				$found_non_empty_timewindows_cnt += 1;
			  }	 
			
			# увеличиваем счетчик слотов
			$timeslot_pos += 2;
		  }
	  
		# если все временные окна пусты
		if ($found_non_empty_timewindows_cnt == 0)
		  {
			# заполняем всю линейку ночной температурой (он же цвет выкл)
			$timeline_html = $timeline_html."<img src='/i/night.png' height='16' width='".(144*2)."'></nobr>&nbsp;24 ч.</strong><br>";	
			$undertimeline_html = $undertimeline_html.$no_timewindows_day_msg;
		  }
		else # если есть непустые временные окна
		  {
			# конец "предыдущего" временного окна = 0 для хронологически первого временного окна
			my $previous_window_end = 0;

			# поскольку временные окна не пересекаются то сортируем их порядок по началу каждого окна (по значениям хэша %window_start_timeslot) 
			foreach my $key ( sort { $window_start_timeslot{$a} <=> $window_start_timeslot{$b} } keys %window_start_timeslot )
				{
					# если зазор не нулевой 
					if ((&hr_min_to_timeslot($window_start{$key}) - $previous_window_end)  > 0 )
					  {
						# если перед началом окна есть промежуток то формируем его 
						$timeline_html = $timeline_html."<img src='/i/night.png' height='16' width='".((&hr_min_to_timeslot($window_start{$key}) - $previous_window_end)*2)."'>";		
					  }
					
					# формируем окно
					$timeline_html = $timeline_html."<img src='/i/day.png' height='16' width='".((&hr_min_to_timeslot($window_end{$key}) - &hr_min_to_timeslot($window_start{$key}))*2)."'>";

					# и заполненный квадрат к нему
					$undertimeline_html = $undertimeline_html."&nbsp;&nbsp;&nbsp;<img src='/i/day.png' width='10' height='10'>&nbsp;<strong>".$window_start{$key}."-".$window_end{$key}."</strong>";
					
					# задаем конец "предыдущего" временного окна
                    $previous_window_end = &hr_min_to_timeslot($window_end{$key});
				}
			
			# после завершения цикла по окнам определяем есть ли ненулевой зазор после последнего окна до конца дня
			if ((144 - $previous_window_end)  > 0 )
			  {
				# добавляем промежуток ночного режима до конца дня 
				$timeline_html = $timeline_html."<img src='/i/night.png' height='16' width='".((144 - $previous_window_end)*2)."'>";		
			  }
	
			# завершаем html код временной линейки	
			$timeline_html = $timeline_html."</nobr>&nbsp;24 ч.</strong><br>";
			$undertimeline_html = $undertimeline_html."</small>";
		  }
	  }

	$this_time_windows_html = $this_time_windows_html."<p>".$timeline_html.$undertimeline_html."</p>\n\n";
	$week_of_day += 1; 
 }

return $this_time_windows_html;

}

#-----------------------------------------------------------------------------------

# функция формирует html строки зонального режима для заданной зоны
# получает тип зоны (1,2,3 или hwc - для горячей воды)

sub generate_zone_sfmode_line_html {
	
# чтение входных параметров
my $this_zone_type = @_[0];

local $current_zone_name = "";
local $current_sfmode = "";
local $checkbox_name = "";

my $line_html = "";

# в зависимости от типа зоны читаем разные переменные регулятора
if ($this_zone_type =~/^[0-9]{1}$/)
  {
	# формируем имя зоны
	$current_zone_name = "ЗОНА&nbsp;".$this_zone_type;
	
	my $this_zone_name = &get_zone_name($this_zone_type);
	
	if ($this_zone_name ne "")
 	  {
		$current_zone_name = $current_zone_name." (".$this_zone_name.")";
	  }	
    
	# формируем имя чекбокса
	$checkbox_name = "z".$this_zone_type;
  }
elsif ($this_zone_type eq "hwc")
  {
	$current_zone_name = "Горячая вода (ГВС)";
	$checkbox_name = $this_zone_type;
  }
else
  {
	return;
  }	

# получаем специальный режим для зоны
my $this_zone_sfmode = &get_zone_sfmode_number($this_zone_type);

# выводим имя зонального режима
if ($this_zone_sfmode ne "")
  {
	if ($this_zone_sfmode eq "0")
	  {
		$current_sfmode = "режим не активен";
	  }
	else
      {
		$current_sfmode = "<span class='oktext'><strong>".$zone_sfmode{$this_zone_sfmode}."</strong></span>";
      } 
  }

$line_html = join("",&ssi_include($page_templates_dir."70000_managezone_sfmode_line.html"));

return $line_html;

}

#-----------------------------------------------------------------------------------

# функция меняет специальный режим для определенной зоны
# получает либо номер зоны, либо hwc для горячей воды, либо пусто (тогда изменяет общее значение SFmode в регуляторе)
# вторым параметром получает номер режима (0|1|2|3|4|5|6)
# ничего не возвращаетб даже при ошибке

sub set_zone_sfmode {

# чтение входных параметров
my $this_zone_type = @_[0];
my $new_sfmode     = @_[1];

# имя зоны для запроса
my $regulator_zone_name = "";

# в зависимости от типа зоны читаем разные переменные регулятора
if ($this_zone_type =~/^[0-9]{1}$/)
  {
	$regulator_zone_name = "z".$this_zone_type;
  }
elsif ($this_zone_type eq "hwc")
  {
	$regulator_zone_name = "Hwc";
  }
elsif ($this_zone_type eq "")
  {
	$regulator_zone_name = "";
  }
else
  {
	return;
  }

# проверяем номер режима
if ($new_sfmode !~/^(0|1|2|3|4|5|6)$/)
  {
	return;
  }

# пишем новый режим
&ebusctl("write $regulator_busname ".$regulator_zone_name."SFMode ".$new_sfmode);

return;

}

# -------------------------------------------------------------------------------


# функция создает html код строк для выбора времени дня с интервалом 1 час
# если получает не 0 и не пустой таймслот то выбирает его

sub generate_time_hr_selection_html {

my $selected_hr = @_[0];

if ($selected_hr !~/^[0-9]{1,2}$/)
  {
	$selected_hr = "";
  }

my $options_html = "";
my $hour = 0;

if ($selected_hr eq "")
  {
	$options_html = '<option value="" selected>не отправлять - выбрано</option>'."\n";
  }
else
  {
	$options_html = '<option value="">не отправлять</option>'."\n";
  }



while ($hour <= 23)
  {
	my $this_selected = "";
	my $selected_sign = "";


	if ($hour == $selected_hr and $selected_hr ne "")
	  {
		$this_selected = " selected";
		$selected_sign = " - выбрано";
	  }

	# добавляем строку опций
	$options_html = $options_html.'<option value="'.$hour.'"'.$this_selected.'>'.sprintf("%02d",$hour).":00".$selected_sign."</option>\n";

	# увеличиваем время
	$hour += 1;
  }

return $options_html;

}

# --------------------------------------------------------------------------------

