# файл содержащий код для управления регулятором серии VRC720
# страница интерфейса [регулятор]

# поверяем не находимся ли мы в ознакомительном режиме
&check_eval_limitations;

# подключаем модуль проверки дат
use Date::Pcalc qw( Delta_Days Delta_DHMS check_date check_time );
use Digest::HMAC_MD5 qw(hmac_md5_hex);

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

				# подключаем  модуль для кодирования имени файла в методе get
				use URI::Escape;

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
				$export_started = $export_started = "<p class='errtext'><strong>Ошибка при запуске процедуры экспорта.</strong></p>";
				$action_output = join("",&ssi_include($page_templates_dir."ctlv2_save_params.html"));			
				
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
		$action_output = join("",&ssi_include($page_templates_dir."ctlv2_save_params.html"));

	  } 
	elsif ($this_todo eq "managemodes") ###### управление режимами регулятора ######
	  {
		# читаем дату регулятора
		local $reg_date = &return_empty_on_error(&ebusctl("read -f $regulator_busname Date"));

		# читаем время регулятора
		local $reg_time = &return_empty_on_error(&ebusctl("read -f $regulator_busname Time"));

		# убираем возврат строки
		$reg_date =~s /\x{0a}//g;
		$reg_time =~s /\x{0a}//g;
		 
		# проверяем не включен ли глобальный режим регулятора
		local $global_mode = &check_regulator_global_mode; 

		# предупреждение о наличии активных режимов "отсутствие"
		local $off_warning_message = "";

		# сообщение об ошибке активации режима "отсутсвие"
		local $activate_away_mode_error_msg = "";
		
		# значение ссылки по умолчанию куда скролируется страница при активации режима отсутсвие 
		local $activate_away_mode_default_anchor = "<a name='away'></a>";
		
		# инициализируем хэш с данными об активных режимах "отсутствие" для различных зон
		local %away_mode_status = ();
		
		# переменная для хранения HTML со статусом зон
		local $away_mode_status_strings = "";
		
		# счетчик активных / запланированных режимов "отсуствие"
		local $active_away_modes_cnt = 0;

		# флаг ошибок чтения состояния режимов "отсуствие"
		local $away_modes_reading_errors_present = 0;

		# переменная для хранения HTML кода активации режима отстутствия для зон
		local $away_mode_activate_strings = "";

		# счетчик доступных для активации режима "отсуствие" зон
		local $available_away_mode_zones_cnt = 0;

		# если режим "none" то читаем состояние режима "отсутствие" для различных зон и заполняем соответствующие хэши
		if ($global_mode eq "none")
		  {
			# читаем состояние режима "отсутствие" и присваиваем переменные
			$away_modes_reading_errors_present = &read_away_mode_state;
		  }

		### включение и выключение системы ###
		
		# флаг необходимости перечитывания состояния "система ВЫКЛ"
		my $reread_required = 0;
		
		# включение системы
		if ($global_mode eq "off" and $this_subaction eq "system_on")
		  {
			# выключаем режим 
			&ebusctl("write $regulator_busname GlobalSystemOff 0");
			
			# выставляем флаг о необходимости перечиать режим
			$reread_required = 1;
		  }
		
		# выключение системы (работает только если нет ошибок чтения режимов)
		if ($global_mode eq "none" and $this_subaction eq "system_off" and $away_modes_reading_errors_present == 0)
		  {
			# если галочка установлена (или не установлена но при этом нет активных режимов "отсутствие") то выключаем систему
			if ($query->param('itakeresponsibility') eq "yes" or ($query->param('itakeresponsibility') ne "yes" and $active_away_modes_cnt == 0))
			  {
				# выключаем режим 
				&ebusctl("write $regulator_busname GlobalSystemOff 1");
				
				# выставляем флаг о необходимости перечиать режим
				$reread_required = 1;
			  }
			elsif ($query->param('itakeresponsibility') ne "yes" and $active_away_modes_cnt > 0) # галочка не установлена но при этом есть активные или запланированные режимы "отсутствие" 
			  {
				# выводим предупрежедние о наличии активных режимов "отсутствие"
				$off_warning_message = "<p class='errtext'><img src='/i/error.svg' height='12'><small><strong> ВНИМАНИЕ!</strong><br>Обнаружены активные или запланированные режимы ".'"отсутствие"'.". Перед выключением системы рекомендуется отменить эти режимы. Если Вы хотите выключить систему без отмены запланированных режимов, поставьте галочку.</small></p><p><input type='checkbox' name='itakeresponsibility' value='yes'>&nbsp;&nbsp;<strong>все равно выключить</strong></p>";
			  }
		  }
		
		# если были изменения и надо перечитать режим
		if ($reread_required)
		  {
			# после задержки перечитываем режим
			sleep (1);
			$global_mode = &check_regulator_global_mode; 
		  }
	 
	
		### управление режимами отсутствие ###
		
		# флаг необходимости перечитывания состояния режимов "отсутствие"
		my $reread_away_modes_required = 0;
		
		# отключение режимов
		if ($global_mode eq "none" and $this_subaction eq "disable_away_mode" and $away_modes_reading_errors_present == 0)
		  {
			# в цикле просматриваем все ключи хэша активных зон и ищем совпадение 
			foreach my $zone_name (keys %away_mode_status) 
			  {
				# выключение если галочка установлена и режим активен либо запланирован
				if ($query->param($zone_name."_selected") eq "yes" and ($away_mode_status{$zone_name} eq "active" or $away_mode_status{$zone_name} eq "scheduled"))
				  {
					# префикс зоны
					my $zone_prefix = "";
					
					# формируем префикс для отопительных зон 
					if ($zone_name =~/^\d{1}$/)
					  {
						$zone_prefix = "z".$zone_name;  
					  }
					elsif ($zone_name eq "hwc")
					  {
						$zone_prefix = "Hwc";
					  }
					
					# если ошибок нет - отменяем режим
					if ($reg_date ne "" and $zone_prefix ne "")
					  {
						# выставляем флаг о необходимости перечитать состояние режима "отсутствие"
						$reread_away_modes_required = 1;
						
						# выставляем дату начала и конца режима на текущую дату а время на 00:00 (и таким образом выключаем режим)
						&ebusctl("write $regulator_busname ".$zone_prefix."HolidayEndDate $reg_date");
						&ebusctl("write $regulator_busname ".$zone_prefix."HolidayStartDate $reg_date");

						&ebusctl("write $regulator_busname ".$zone_prefix."HolidayEndTime 00:00:00");						
						&ebusctl("write $regulator_busname ".$zone_prefix."HolidayStartTime 00:00:00");
					  }
				  }
			  }
		  }


		# активация режимов
		if ($global_mode eq "none" and $this_subaction eq "activate_away_mode" and $away_modes_reading_errors_present == 0)
		  {
			# проверяем формат начальной даты
			my ($err_msg,$start_day,$start_month,$start_year) = &check_date_format(scalar $query->param('mode_start_date'));

			if ($err_msg ne "")
			  {
				$activate_away_mode_error_msg = "<p class='errtext'><img src='/i/error.svg' height='12'><small><strong> ОШИБКА</strong></small><br>".$err_msg." начала режима</p>";
			  }
			else
			  {
				# проверяем формат конечной даты
				my ($err_msg,$end_day,$end_month,$end_year) = &check_date_format(scalar $query->param('mode_end_date'));

				if ($err_msg ne "")
				  {
					$activate_away_mode_error_msg = "<p class='errtext'><img src='/i/error.svg' height='12'><small><strong> ОШИБКА</strong></small><br>".$err_msg." окончания режима</p>";
				  }
				else # даты верные - теперь проверяем время
				  {
					# проверяем формат времени начала
					my ($err_msg,$start_hr,$start_min) = &check_time_format(scalar $query->param('mode_start_time'));

					if ($err_msg ne "")
					  {
						$activate_away_mode_error_msg = "<p class='errtext'><img src='/i/error.svg' height='12'><small><strong> ОШИБКА</strong></small><br>".$err_msg." начала режима</p>";
					  }
					else
					  {
						# проверяем формат времени окончания
						my ($err_msg,$end_hr,$end_min) = &check_time_format(scalar $query->param('mode_end_time'));

						if ($err_msg ne "")
						  {
							$activate_away_mode_error_msg = "<p class='errtext'><img src='/i/error.svg' height='12'><small><strong> ОШИБКА</strong></small><br>".$err_msg." окончания режима</p>";
						  }
						else # дата и время начала и завершения имеют правильный формат
						  {
							# проверяем разницу дней, часов, минут, секнд конца и начала режима (если она равна 0 то режим не работает)
							my ($Dd,$Dh,$Dm,$Ds) = Delta_DHMS($start_year,$start_month,$start_day, $start_hr,$start_min,0, $end_year,$end_month,$end_day, $end_hr,$end_min,0);

							# проверяем длительность режима (должна быть не нулевая)
							if (&check_DHMS_delta_positive($Dd,$Dh,$Dm,$Ds) == 0)
							  {
								$activate_away_mode_error_msg = "<p class='errtext'><img src='/i/error.svg' height='12'><small><strong> ОШИБКА</strong></small><br>дата и время окончания должны быть позже даты и времени начала</p>";
							  }
							else
							  {	
								# далее проверяем разницу в днях между датой регулятора и началом режима
								
								# получаем день месяц год регулятора
								my ($reg_day,$reg_month,$reg_year) = split(/\./, $reg_date );

								# проверям правильность даты регулятора
								if (check_date($reg_year,$reg_month,$reg_day) != 1)
								  {
									$activate_away_mode_error_msg = "<p class='errtext'><img src='/i/error.svg' height='12'><small><strong> ОШИБКА</strong></small><br>невозможно получить текущую дату регулятора</p>";
								  }
								else
								  {								
									# далее проверяем чтобы дата начала режима была равна или позже даты регулятора 
									if (Delta_Days($reg_year,$reg_month,$reg_day,$start_year,$start_month,$start_day) < 0 )
									  {
										$activate_away_mode_error_msg = "<p class='errtext'><img src='/i/error.svg' height='12'><small><strong> ОШИБКА</strong></small><br>дата начала не должна быть раньше текущей даты</p>";
									  }
									else # даты и время начала и конца корректные - можно устанавливать режим отсутсвие для выбранных зон
									  {
										# в цикле просматриваем все ключи хэша активных зон и ищем совпадение 
										foreach my $zone_name (keys %away_mode_status) 
										  {
											# выключение если галочка установлена и режим активен либо запланирован
											if ($query->param($zone_name."_activate") eq "yes" and $away_mode_status{$zone_name} eq "available")
											  {
												# выставляем флаг о необходимости перечитать состояние режима "отсутствие"
												$reread_away_modes_required = 1;
												
												# префикс зоны
												my $zone_prefix = "";
																								
												# формируем префикс для отопительных зон 
												if ($zone_name =~/^\d{1}$/)
												  {
													$zone_prefix = "z".$zone_name;
													
													# если передается температура зоны в режиме отсутсвие то проверяем ее формат и сохраняем в переменную
													if ($query->param($zone_name."_away_temp") =~/^\d{1,2}(|\.0|\.5)$/)
													  {
														# проверяем диапазон температуры
														if (($query->param($zone_name."_away_temp")*1) <= 30 and ($query->param($zone_name."_away_temp")*1) >= 5)
														  {
															# записываем температуру зоны в режиме отсуствие
															&ebusctl("write $regulator_busname ".$zone_prefix."HolidayTemp ".scalar $query->param($zone_name."_away_temp"));
														  }
													  }
												  }
												elsif ($zone_name eq "hwc")
												  {
													$zone_prefix = "Hwc";
												  }
											  
												# далее записываем даты и время начала и завершения режима отсутствие
												&ebusctl("write $regulator_busname ".$zone_prefix."HolidayEndDate $end_day".".".$end_month.".".$end_year);
												&ebusctl("write $regulator_busname ".$zone_prefix."HolidayStartDate $start_day".".".$start_month.".".$start_year);

												&ebusctl("write $regulator_busname ".$zone_prefix."HolidayEndTime $end_hr:$end_min:00");						
												&ebusctl("write $regulator_busname ".$zone_prefix."HolidayStartTime $start_hr:$start_min:00"); 
											  }
										  }
									  }
								  }																
							  }	
						  }
					  }
				  }
			  }
		  }
		
		# если были изменения и надо перечитать режим
		if ($reread_away_modes_required or $reread_required)
		  {
			# после задержки перечитываем режим
			sleep (1);
			
			# очищаем хэш активных режимов
			%away_mode_status = ();
			
			# сбрасываем счетчики
			$active_away_modes_cnt = 0;
			$available_away_mode_zones_cnt = 0;
			
			# очищаем переменные с HTML
			$away_mode_status_strings = "";
			$away_mode_activate_strings = "";
						
			# читаем состояние режима "отсутствие" и присваиваем переменные
			$away_modes_reading_errors_present = &read_away_mode_state;
		  }
	
		# после изменения параметров
		# показ HTML для режимов регулятора

		# инициалиируем html глобальных режимов
		local $global_modes_html = "";

		# инициализируем сообщение о запланированных режимах
		local $sheduled_mode_message = "";

		# если глобальный режим включен
		if ($global_mode eq "off")
		  {
			# действие - включение системы
			local $mode_subaction = "system_on";

			# выводим кнопку включения
			local $button_html = "<input class='button-outline' type='submit' value='включить систему'>";
			
			# выводим html для режима "система ВЫКЛ"
			$global_modes_html = join("",&ssi_include($page_templates_dir."ctlv2_manage_modes_mode_off.html"));
		  }
		elsif ($global_mode eq "none") # глобальный режим выключен
		  {
			# выводим список всех режимов с параметрами для каждого 
			
			### режим "отсутствие" ###
			
			# по умолчанию элементы управления отключения и включения режима выключены
			local $disable_off_controls = "disabled";
			local $disable_on_controls = "disabled";
			
			# если ошибки чтения то выводим сообщение
			if ($away_modes_reading_errors_present == 1)
			  {
				$away_mode_status_strings = '<p class="errtext"><img src="/i/error.svg" height="12" width="12"> ошибка чтения состояния режима</p>';
				$away_mode_activate_strings = "";
			  }
			elsif($away_modes_reading_errors_present == 0)
			  {
				if ($active_away_modes_cnt == 0)
				  {
					$away_mode_status_strings = '<p><img src="/i/info.svg" style="vertical-align:middle" height="14" width="14"> нет активных или запланированных режимов</p>';
				  }
				elsif($active_away_modes_cnt > 0)
				  {
					# включаем элементы управления
					$disable_off_controls = "";
				  } 

				if ($available_away_mode_zones_cnt == 0)
				  {
					$away_mode_activate_strings = '<p><img src="/i/info.svg" style="vertical-align:middle" height="14" width="14"> нет доступных зон для активации режима</p>';
				  }
				elsif($available_away_mode_zones_cnt > 0)
				  {
					# включаем элементы управления
					$disable_on_controls = "";
				  } 
			  }
			
			# убираем секунды из времени регулятора
			local $start_reg_time = "";

			# убираем секунды из времени (если присутствуют)
			if ($reg_time =~ /^(\d{1,2}):(\d{1,2})/)
			  {
				$start_reg_time = "$1:$2";
			  }
			
			# если ошибка при активации то выводим ссылку на это место
			if ($activate_away_mode_error_msg ne "")
			  {
			    # добавляем якорь на ошибку
				$activate_away_mode_error_msg = "<a name='away'></a>".$activate_away_mode_error_msg;
				
				# убираем якорь по умолчанию
				$activate_away_mode_default_anchor = "";
			  }
			
			
			# формируем HTML режима "отсутствие"
			$global_modes_html = join("",&ssi_include($page_templates_dir."ctlv2_manage_modes_away_mode.html"));
						
			# разделитель
			$global_modes_html = $global_modes_html."<hr style='margin-bottom:2rem; margin-top:2rem'>";


			### выключение системы ###

			# действие - включение системы
			local $mode_subaction = "system_off";

			# выводим кнопку включения
			local $button_html = "<input class='button' type='submit' value='выключить систему'>";

			# выводи HTML режима "отсутствие"
			$global_modes_html = $global_modes_html.join("",&ssi_include($page_templates_dir."ctlv2_manage_modes_mode_off.html"));
		  }
		else # ошибка чтения режима
		  {
			 $global_modes_html = "<p class='errtext'><img src='/i/error.svg' height='12' width='12'> управление режимами работы регулятора невозможно поскольку не удалось определить текущий режим работы регулятора.</p>";
		  }
		
		# собираем весь html
		$action_output = join("",&ssi_include($page_templates_dir."ctlv2_manage_modes.html"));   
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
				if ($new_date =~/^\d{1,2}\.\d{1,2}\.\d{4}$/)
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
				if ($new_time =~ /^(\d{1,2}):(\d{1,2})$/)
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
			elsif ($this_subaction eq "manualset")
			  {
				$err_message = "одно из полей не заполнено";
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
			$dbh->do("INSERT INTO regulator (optname,optvalue) SELECT 'datetime_auto_correction_enabled','yes' WHERE NOT EXISTS(SELECT 1 FROM regulator WHERE optname LIKE 'datetime_auto_correction_enabled')");
		  }		
		
		# выключение автокоррекции даты и времени
		if ($this_subaction eq "disable_auto_correction")
		  {
			$dbh->do("DELETE FROM regulator WHERE optname LIKE 'datetime_auto_correction_enabled'");
		  }
		# читаем дату регулятора
		local $reg_date = &ebusctl("read -f $regulator_busname Date");
		$reg_date = &return_empty_on_error($reg_date); 
		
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
		$action_output = join("",&ssi_include($page_templates_dir."ctlv2_manage_datetime.html"));   
	  }
	elsif ($this_todo eq "managetimeprog" or $this_todo eq "renamezone" or $this_todo eq "managetimewindows") ###### управление временными программами и параметрами и переименовывание зоны отопления ######
	  {
		# проверяем не включен ли глобальный режим регулятора
		my $global_mode = &check_regulator_global_mode; 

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
			
			# проверяем есть ли такая зона в конфигурации и запрошенное действие
			if ($zone =~/^\d{1}$/ and (&read_regulator_option("z".$zone."_present") eq "yes") and (($eval_limitation == 1 and (&get_min_zone_number_selected_by_user) == $zone) or $eval_limitation == 0)) ######
			  {
				# читаем код статуса для зоны
				my $zone_status_code = &get_zone_status_code($zone);	
					
				# проверяем включен ли режим отсутствие
				if ($zone_status_code =~ /^\d{1,2}$/ and $zone_status_code ne "7") # выключен режим отсутствие 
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
							$action_output = join("",&ssi_include($page_templates_dir."ctlv2_rename_zone.html")); 
						  }
						elsif($this_todo eq "managetimewindows" and ($query->url_param('day') =~/^(1|2|3|4|5|6|7)$/ or $query->param('day') =~/^(1|2|3|4|5|6|7)$/)) ## редактирование временных окон для дня недели ##
						  {
							# читаем имя зоны
							local $current_zone_name = &get_zone_name($zone);
							
							# читаем номер дня недели для редактирования
							local $day_num = $query->url_param('day');
							
							if ($day_num !~/^(1|2|3|4|5|6|7)$/)
							  {
								$day_num = $query->param('day');
							  }
							
							# если сохраняем временные окна
							if ($this_subaction eq "savetimewindows")
							  {
								# сбрасываем сообщение об ошибках (пусто = нет ошибок) - глобальная переменная
								$err_message = "";
								
								# инициализируем глобальный массив с командами для записи временнных окон
								@write_timeslots_cmd_array = ();
								
								# проверяем правильность параметров на запись временных окон
								&read_and_check_timewindows_params_for_saving;

								# если ошибки нет, то вызываем функцию записи временных окон (передаем ей номер зоны, день недели и ссылку на массив с командами для записи)
								if ($err_message eq "")
								  {
									# записываем временные окна - если были ошибки при записи то $err_message будет не пусто
									$err_message = &save_timewindows_for_zone_day($zone, $day_num, \@write_timeslots_cmd_array)
								  }
							  }

							# если копируем временные окна на другой день недели
							if ($this_subaction eq "copytwsettings" and $query->param('destinationday') =~/^(1|2|3|4|5|6|7)$/ and $query->param('combined_cmd_string') ne "" and $query->param('cmd_confirmation') ne "")
							  {
								# формируем контрольную сумму
								my $session_token = (&get_userdetails_by_userid($CUID))[2]; 

								# проверяем целостность строки временных окон
								if (hmac_md5_hex(scalar $query->param('combined_cmd_string').$session_token."twcmdconfvartext") eq $query->param('cmd_confirmation'))
								  {
									my @copy_timeslots_cmd_array;
									
									if ($query->param('combined_cmd_string') eq "notimeslots")
									  {
										@copy_timeslots_cmd_array = ();
									  }
									else
									  {
										@copy_timeslots_cmd_array = split(/\|/, scalar $query->param('combined_cmd_string') )
									  }
									
									# инициализируем сообщение диагностики о применении временных окон (пусто = нет ошибок) - глобальная переменная
									$tw_copy_diag_message = "";
								
									# записываем временные окна - если были ошибки при записи то $err_message будет не пусто
									my $err_message = &save_timewindows_for_zone_day($zone, scalar $query->param('destinationday'), \@copy_timeslots_cmd_array);
								 
									if ($err_message ne "")
									  {
										$tw_copy_diag_message = $err_message;
									  }
									else
									  {
										$tw_copy_diag_message = "<p class='oktext'>текущие настройки временных окон успешно применены ко дню недели: <a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managetimewindows&zone=$zone&day=".$query->param('destinationday')."&rnd=$rnd' $link_pageloader_js><strong>".$rusweekdays{$query->param('destinationday')}."</strong></a></p>";
									  }
								  }
							  }

							# если копируем временные окна на все дни недели
							if ($this_subaction eq "copytwsettings" and $query->param('destinationday') eq "week" and $query->param('day') =~/^(1|2|3|4|5|6|7)$/ and $query->param('combined_cmd_string') ne "" and $query->param('cmd_confirmation') ne "")
							  {
								# формируем контрольную сумму
								my $session_token = (&get_userdetails_by_userid($CUID))[2]; 

								# проверяем целостность строки временных окон
								if (hmac_md5_hex(scalar $query->param('combined_cmd_string').$session_token."twcmdconfvartext") eq $query->param('cmd_confirmation'))
								  {
									my @copy_timeslots_cmd_array;
											
									if ($query->param('combined_cmd_string') eq "notimeslots")
									  {
										@copy_timeslots_cmd_array = ();
									  }
									else
									  {
										@copy_timeslots_cmd_array = split(/\|/, scalar $query->param('combined_cmd_string') )
									  }
							
									# инициализируем сообщение диагностики о применении временных окон (пусто = нет ошибок) - глобальная переменная
									$tw_copy_diag_message = "";

									# инициализируем сообщение об ошибке
									my $err_message = "";
									
									# инициализируем день недели
									my $this_week_day = 1;
									
									# в цикле записываем все дни недели кроме текущего (он уже записан)
									while ($this_week_day <= 7)
									  {
										# пропускаем (не записываем текущий день)
										if ($this_week_day == ($query->param('day')*1))
										  {
											# увеличиваем счетчик дней
											$this_week_day+=1;
										  }
										else
										  {
											# записываем временные окна - если были ошибки при записи то $err_message будет не пусто
											$err_message = $err_message.&save_timewindows_for_zone_day($zone, $this_week_day, \@copy_timeslots_cmd_array);
									  
											# увеличиваем счетчик дней
											$this_week_day+=1;
										  }
									  }								
									
									# если были ошибки
									if ($err_message ne "")
									  {
										$tw_copy_diag_message = $err_message;
									  }
									else
									  {
										$tw_copy_diag_message = "<p class='oktext'>текущие настройки временных окон успешно применены ко <a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managetimewindows&zone=$zone&rnd=$rnd' $link_pageloader_js><strong>всем дням недели</strong></a>.</p>";
									  }
								  }
							  }
							
							# читаем и показываем текущие временные окна вместе с элементами редактирования
							local $time_window_html = &show_time_windows_for_zone_day($zone,$day_num,0,1);
							
							# собираем весь html
							$action_output = join("",&ssi_include($page_templates_dir."ctlv2_edit_day_timewindows.html"));
						  }
						else ## если не переименовывание и не редактирование временных окон - то значит редактирование параметров зоны ##
						  {
							# изменение параметров зоны - сохранение желаемых температуры
							if ($this_subaction eq "savetemp" and $query->param('manual_temp') =~/^\d{1,2}(|\.0|\.5)$/ and $query->param('night_temp') =~/^\d{1,2}(|\.0|\.5)$/)
							  {
								# проверяем диапазон температуры в ручном режиме
								if (($query->param('manual_temp')*1) <= 30 and ($query->param('manual_temp')*1) >= 5)
								  {
									# записываем температуру в ручном режиме
									&ebusctl("write $regulator_busname z".$zone."HeatingRoomTempDesiredManualControlled ".scalar $query->param('manual_temp'));
								  }
								
								# проверяем диапазон ночной температуры
								if (($query->param('night_temp')*1) <= 30 and ($query->param('night_temp')*1) >= 5)
								  {
									# записываем ночную температуру
									&ebusctl("write $regulator_busname z".$zone."SetBackTemp ".scalar $query->param('night_temp'));
								  }
									
								# если при записи происходят ошибки то ничего не выводим т.к. успешное обновление температур заметно по их изменению 
							  }

							# инициализируем диагностику записи всех временных окон
							local $set_temp_for_all_windows_result = "";		
							
							# если происходит обновление температуры внутри всех настроенных временных окон
							if ($this_subaction eq "override_all_windows_temp" and $query->param('inside_window_temp') =~/^\d{1,2}(|\.0|\.5)$/ )
							  {
								# проверяем диапазон температуры
								if (($query->param('inside_window_temp')*1) <= 30 and ($query->param('inside_window_temp')*1) >= 5)
								  {
									# записываем температуру для каждого настроенного временного окна в текущей отопительной зоне
									$set_temp_for_all_windows_result = &update_all_timewindows_temp_for_zone($zone, ($query->param('inside_window_temp')*1));
								  }
							  }
							
							# вывод HTML зоны
							
							# читаем имя зоны
							local $zone_name = &get_zone_name($zone);

							# если имя не пусто - то добавляем скобки 
							if ($zone_name ne "")
							  {
								$zone_name = "<strong>".$zone_name."</strong>";
							  }

							# получаем температуру в ручном режиме и ночную температуры для зоны
							my $this_manual_temp = &get_zone_temp($zone, "manual");
							my $this_night_temp = &get_zone_temp($zone, "night");
							
							
							# если ошибка при получении температуры то выключаем кнопку сохранения
							if ($this_manual_temp eq "" or $this_night_temp eq "")
							  {
								$disable_savetemp = " disabled";
							  }
							
							# формируем выпадающие списки для температуры в ручном режиме и ночной температур
							local $manual_temp_options = &generate_zone_temperature_selection_string_list_html($this_manual_temp);
							local $night_temp_options = &generate_zone_temperature_selection_string_list_html($this_night_temp);

							# формируем визуализацию временных программ для каждого дня недели 
							local $time_windows_html = "";

							# инициализируем хэш всех температур всех временных окон (глобальная переменная)
							%timewindows_temp = ();
							
							# счетчик дней
							my $day_num_cnt = 1;
							
							# в цикле добавляем временные окна по каждому дню недели
							while ($day_num_cnt < 8)
							  {
								$time_windows_html = $time_windows_html.&show_time_windows_for_zone_day($zone,$day_num_cnt,1,0); # 1 означает что дни недели - ссылки, 0 - не выводим html редактирования окон 
								$day_num_cnt +=1;
							  }


							# единая температура для окон
							my $temp_for_all_windows = "";

							# количество разных температур
							my $window_temeperature_count = keys %timewindows_temp;
							
							# если хэш имеет только один элемент (единая температура для всех окон, то выбираем ее в выпадающем списке)
							if ($window_temeperature_count == 1)
							  {
								($temp_for_all_windows) = keys %timewindows_temp; 
							  }
							
							# выводим выпадающий список для установки температуры внутри всех временных окон
							local $day_temp_options = &generate_zone_window_temperature_selection_html($temp_for_all_windows); 
							
							# собираем весь html зоны
							$action_output = join("",&ssi_include($page_templates_dir."ctlv2_edit_zone.html")); 
						  }
					  }
					elsif ($this_sfmode_number =~ /^(1|2|3|4|5|6)$/) # включен режим 
					  {
						# сообщение о включенном зональном режиме
						$action_output = "<center><p><br>Для отопительной зоны $zone<br>включен специальный режим<h4><strong>".$zone_sfmode{$this_sfmode_number}."</strong></h4>Чтобы изменять настройки зоны<br>необходимо сначала отключить специальный режим<br><br><a href='/cgi-bin/webcontrol.cgi?exec=status&todo=managezone&subaction=cancelsfmode&zone=$zone&rnd=$rnd' class='button' $link_pageloader_js>отключить специальный режим</a></p></center>";
					  }
					else
					  {
						# сообщение об ошибке чтения зонального режима
						$action_output = "<center><p class='errtext'><br><img src='/i/error.svg' height='12' width='12'> Для отопительной зоны $zone<br>не удалось прочитать текущий специальный режим.<br>Редактирование параметров зоны недоступно.</p></center>";
					  }
				  }
				 elsif ($zone_status_code eq "7")
				  {
					# сообщение о включенном режиме "отсутствие"
					$action_output = "<center><br><p class='errtext'><img src='/i/error.svg' height='12' width='12'> изменение настроек невозможно так как для отопительной зоны $zone активен режим ".'"отсутствие"'.".<br><br><a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managemodes&rnd=".$rnd."' class='button' $link_pageloader_js>режимы работы регулятора</a></p></center>";
				  }
				else # не удалось прочитать статус зоны
				  {
					# сообщение об ошибке чтения статуса зоны (режим отсутсвие)
					$action_output = "<center><p class='errtext'><br><img src='/i/error.svg' height='12' width='12'> Для отопительной зоны $zone<br>не удалось прочитать текущий режим.<br>Редактирование параметров зоны недоступно.</p></center>";
				  }
			  } # если присутствует зона ГВС или Циркуляции
			elsif (($zone eq "hwc" and &read_regulator_option("hotwater_present") eq "yes") or ($zone eq "circ" and &read_regulator_option("circulation_present") eq "yes")) ###### ГВС и циркуляция
			  {
				# читаем код статуса для зоны
				my $zone_status_code = &get_zone_status_code("hwc");	
					
				# проверяем включен ли режим отсутствие
				if ($zone_status_code =~ /^\d{1,2}$/ and $zone_status_code ne "7") # выключен режим отсутствие 
				  {	
					# проверяем не активен ли sfmode (зональный режим) для ГВС 
					my $this_sfmode_number = &get_zone_sfmode_number("hwc");
					
					# если зональный режим не активен
					if ($this_sfmode_number eq "0")
					  {
						# инициализируем переменные для формирования строк выбора времени начала и конца каждого окна
						local $time_selection_html_w1s = "";
						local $time_selection_html_w1e = "";

						local $time_selection_html_w2s = "";
						local $time_selection_html_w2e = "";

						local $time_selection_html_w3s = "";
						local $time_selection_html_w3e = "";
						
						# по умолчанию включаем сохранение окон
						local $disable_savewindows = "";
						
						# изменение параметров

						# если зона ГВС и изменение параметров зоны - сохранение желаемых температуры
						if ($zone eq "hwc" and $this_subaction eq "savetemp" and $query->param('hwc_temp') =~/^\d{2}(|\.0)$/)
						  {
							# проверяем диапазон температуры
							if (($query->param('hwc_temp')*1) <= 70 and ($query->param('hwc_temp')*1) >= 35)
							  {
								# записываем температуру ГВС
								&ebusctl("write $regulator_busname HwcTempDesired ".scalar $query->param('hwc_temp'));
							  }
								
							# если при записи происходят ошибки то ничего не выводим т.к. успешное обновление температур заметно по их изменению 
						  }

						# изменение параметров ГВС или циркуляции - сохранение временных окон	
						if ($this_subaction eq "savetimewindows")
						  {
							# выделено в отдельный код из-за повторяемости
							&save_time_windows_for_hwc_circ($zone);
						  }

						# формируем визуализацию временных программ для каждого дня недели 
						local $time_windows_html = &show_time_windows_for_hwc_circ($zone);

						# создаем выпадающие списки для временных окон
						&generate_timewindows_seletion;
						
						# если отображаем показания для ГВС
						if ($zone eq "hwc")
						  {
							# получаем желаемую температуру ГВС
							my $this_hwc_temp = &get_hwc_temp;

							if ($this_hwc_temp eq "")
							  {
								$disable_savetemp=" disabled";
							  }
						
							# формируем выпадающий список для температуры ГВС
							local $hwc_temp_options = &generate_hwc_temperature_selection_string_list_html($this_hwc_temp);
														
							# выводим html настройки приготовления горячей воды
							$action_output = join("",&ssi_include($page_templates_dir."ctlv2_edit_hwc.html"));
						  }
						 else # если не ГВС то циркуляция
						  {
							# выводим HTML настройки зоны циркуляции 
							$action_output = join("",&ssi_include($page_templates_dir."ctlv2_edit_circ.html"));
						  }
					  }
					elsif ($this_sfmode_number =~ /^(1|2|3|4|5|6)$/) # включен режим 
					  {
						# сообщение о включенном зональном режиме
						$action_output = "<center><p><br>Для приготовления горячей воды<br>включен специальный режим<h4><strong>".$zone_sfmode{$this_sfmode_number}."</strong></h4>Чтобы изменять настройки<br>необходимо сначала отключить специальный режим<br><br><a href='/cgi-bin/webcontrol.cgi?exec=status&todo=managezone&subaction=cancelsfmode&zone=hwc&rnd=$rnd' class='button' $link_pageloader_js>отключить специальный режим</a></p></center>";
					  }
					else
					  {
						# сообщение об ошибке чтения зонального режима
						$action_output = "<center><p class='errtext'><br><img src='/i/error.svg' height='12' width='12'> Для приготовления горячей воды<br>не удалось прочитать текущий специальный режим.<br>Редактирование параметров недоступно.</p></center>";
					  }
				  }
				elsif ($zone_status_code eq "7")
				  {
					# сообщение о включенном режиме "отсутствие"
					$action_output = "<center><br><p class='errtext'><img src='/i/error.svg' height='12' width='12'> изменение настроек невозможно так как для приготовления горячей воды активен режим ".'"отсутствие"'.".<br><br><a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managemodes&rnd=$rnd' class='button' $link_pageloader_js>режимы работы регулятора</a></p></center>";
				  }
				else # не удалось прочитать статус зоны
				  {
					# сообщение об ошибке чтения статуса зоны (режим отсутсвие)
					$action_output = "<center><p class='errtext'><br><img src='/i/error.svg' height='12' width='12'> Для приготовления горячей воды<br>не удалось прочитать текущий режим.<br>Редактирование параметров недоступно.</p></center>";
				  }
			  }
			else # нет такой зоны в текущих настройках ######
			  {
				# показываем основное меню раздела
				local $zone_management_menu_html = &generate_zonemanagement_menu_html;

				# выводим меню
				$action_output = join("",&ssi_include($page_templates_dir."ctlv2_setup_menu.html"));
			  }
		  }
		elsif ($global_mode eq "off") # включен режим "система ВЫКЛ."
		  {
			$action_output = "<center><br><p class='errtext'><img src='/i/error.svg' height='12' width='12'> изменение настроек невозможно так как активен режим работы регулятора ".'"система ВЫКЛ"'.".<br><br><a href='/cgi-bin/webcontrol.cgi?exec=regulator&todo=managemodes&rnd=".$rnd."' class='button' $link_pageloader_js>режимы работы регулятора</a></p></center>";
		  }
		else # ошибка чтения глобального режима
		  {
			$action_output = "<center><p class='errtext'><br><img src='/i/error.svg' height='12' width='12'> не удалось прочитать текущий режим регулятора.<br>Выполнение действия невозможно.</p></center>";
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
			$action_output = join("",&ssi_include($page_templates_dir."ctlv2_manage_maintenencenotification.html"));   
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
		$action_output = join("",&ssi_include($page_templates_dir."ctlv2_setup_menu.html"));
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

# проверяем включена ли зона в настройках программы 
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

sub generate_timewindows_seletion {

# формируем строки для выбора времени и передаем текущий выбор (чтобы не сбрасывались в случае ошибки)
$time_selection_html_w1s = &generate_time_selection_list_html(scalar $query->param("timeslot1_start"));
$time_selection_html_w1e = &generate_time_selection_list_html(scalar $query->param("timeslot1_end"));

$time_selection_html_w2s = &generate_time_selection_list_html(scalar $query->param("timeslot2_start"));
$time_selection_html_w2e = &generate_time_selection_list_html(scalar $query->param("timeslot2_end"));

$time_selection_html_w3s = &generate_time_selection_list_html(scalar $query->param("timeslot3_start"));
$time_selection_html_w3e = &generate_time_selection_list_html(scalar $query->param("timeslot3_end"));
	
return;

}

# --------------------------------------------------------------------------------

# функция преобразует время в формате чч:мм в номер таймслота
# получает валидное значение времени.

sub hr_min_to_timeslot {

# чтение входных параметров
my $this_time = @_[0];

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
# получает либо "hwc" либо "circ"

sub save_time_windows_for_hwc_circ {

# чтение входных параметров
my $this_zone_type = @_[0];

# имя параметра зоны
my $regulator_zone_name = "";

# в зависимости от зоны записываем в разные переменные регулятора
if ($this_zone_type eq "hwc")
  {
	$regulator_zone_name = "hwcTimer.";
  }
elsif ($this_zone_type eq "circ")
  {
	$regulator_zone_name = "ccTimer.";
  }

# инициализируем команду для стирания всех временных окон для выбранного дня
my $delete_time_windows_cmd = "";

# инициализируем массив с командами для записи временнных окон
my @timeslots_cmd_array = ();

# если все окна выставлены в пусто ("") то формирем команду для удалния всех окон дня
if ($query->param("timeslot1_start") eq "" and $query->param("timeslot1_end") eq "" and $query->param("timeslot2_start") eq "" and $query->param("timeslot2_end") eq "" and $query->param("timeslot3_start") eq "" and $query->param("timeslot3_end") eq "")
  {
	# формируем команду для удаления всех временных окон дня
	$delete_time_windows_cmd = "0;0;00:00;00:00;ff ff";
  }
else
  {
	# проверяем все окна на формат и если соответствует то добавляем в хэши
	my $window_cnt = 1;
	my $found_valid_windows = 0;	

	my %timeslot_start;
	my %timeslot_end;
	my %timeslot_number;
	
	# нет ошибки
	$err_message = "";
	
	while ($window_cnt <=3)
	  {
		# начало и конец окна валидные цифры
		if ($query->param("timeslot".$window_cnt."_start") =~/^\d{1,3}$/ and $query->param("timeslot".$window_cnt."_end") =~/^\d{1,3}$/)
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
			if ($query->param("timeslot".$window_cnt."_start") =~/^\d{1,3}$/ or $query->param("timeslot".$window_cnt."_end") =~/^\d{1,3}$/)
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
		# инициализируем счетчики
		my $previous_timeslot_start = 0;
		my $previous_timeslot_end = 0;
		my $previous_timeslot_number = "";

		# индекс массива с командами для записи временных окон
		my $timeslots_cmd_array_index = 0;

		# поскольку временные окна не пересекаются то сортируем их порядок по началу каждого окна (по ***значениям*** ключей хэша %timeslot_start) 
		foreach my $key ( sort { $timeslot_start{$a} <=> $timeslot_start{$b} } keys %timeslot_start)
		  {

			if ($timeslot_start{$key}*1 - $previous_timeslot_end < 0)
			  {
				$err_message="<p class='errtext'>Временные окна ".$previous_timeslot_number." и ".$timeslot_number{$key}." не должны пересекаться!</p>";
				last;
			  }
				
			$previous_timeslot_start = $timeslot_start{$key}*1;
			$previous_timeslot_end = $timeslot_end{$key}*1;
			$previous_timeslot_number = $timeslot_number{$key};
			
			# добавляем сформированную команду на запись в массив		
			$timeslots_cmd_array[$timeslots_cmd_array_index] = &timeslot_to_hr_min($previous_timeslot_start).";".&timeslot_to_hr_min($previous_timeslot_end).";ff ff";
			
			# увеличиваем индекс массива
			$timeslots_cmd_array_index += 1;
		  }
	  }
	else # ошибка (сообщение об ошибке не пусто или не найдены потенциально правильные окна)
	  {
		return;
	  }
  }

# размер массива - количество слотов для записи
my $number_of_slots_to_write = @timeslots_cmd_array;

# если не удаление слотов и пустой массив со слотами или ошибка то выходим
if ($delete_time_windows_cmd eq "" and ($number_of_slots_to_write == 0 or $err_message ne ""))
  {
	return;
  }

# если дошли до данного места то ошибок нет и сформирован массив с данными окон на запись, либо мы производим удаление всех окон для выбранных дней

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
		# флаг успешной записи
		my $successfull_writing = 1;

		# eсли команда на очищение 
		if ($delete_time_windows_cmd ne "")
		  {
			my $result = &ebusctl("write $regulator_busname ".$regulator_zone_name.$weekdays{$day_of_week}.' "'.$delete_time_windows_cmd.'"');
			
			# если ошибка при записи
			if ($result ne "done\x{0a}")
			  {
				$successfull_writing = 0;
			  }
		  }
		else # если идет запись слотов
		  {
			my $this_timeslot_number = 0;
			
			while ($this_timeslot_number < $number_of_slots_to_write)
			  {
			
				my $result = &ebusctl("write $regulator_busname ".$regulator_zone_name.$weekdays{$day_of_week}.' "'.$this_timeslot_number.";".$number_of_slots_to_write.";".$timeslots_cmd_array[$this_timeslot_number].'"');
				
				# если ошибка при записи
				if ($result ne "done\x{0a}")
				  {
					$successfull_writing = 0;
					last;
				  }
			
				# увеличиваем счетчик
				$this_timeslot_number +=1 ;
			  }
		  }
	
		# если успешно записано
		if ($successfull_writing == 1)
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
	$err_message="<p class='oktext'>временные окна успешно изменены для следующих дней: $processed_days</p>";
  }

return;

}

# --------------------------------------------------------------------------------

# функция возвращает HTML для выпадающих списков времени начала и окончания каждого временного окон а также выводит визуализацию временных окон по дням недели (повторяющийся код)   
# получает либо "hwc" либо "circ", возвращет HTML зоны

sub show_time_windows_for_hwc_circ {

# чтение входных параметров
my $this_zone_type = @_[0];

my $no_timewindows_day_msg = "";
my $img_name = "";

# в зависимости от зоны генерируем разный HTML
if ($this_zone_type eq "hwc")
  {
	$no_timewindows_day_msg = '&nbsp;&nbsp;&nbsp;<strong>горячая вода выключена весь день</strong></small><br>';
	$img_name = "stap"; 
 }
elsif ($this_zone_type eq "circ")
  {
	$no_timewindows_day_msg = '&nbsp;&nbsp;&nbsp;<strong>циркуляция выключена весь день</strong></small><br>';
	$img_name = "scirc"; 
 }

my $this_time_windows_html = "";

# начинаем с понедельника
my $week_of_day = 1;

# читаем временные окна для выбранной зоны для каждого дня недели
while ($week_of_day < 8)
  {
	# читаем параметры временных окон для заданного дня
	my @complete_time_windows_data = &get_time_windows_data ($this_zone_type, $week_of_day);

    my $timeline_html = '<input type="checkbox" name="day_'.$week_of_day.'" value="yes">&nbsp;&nbsp;<strong>'.$rusweekdays{$week_of_day}.'</strong><br>';
	my $undertimeline_html = "";

	# обрабатываем полученные данные
	if ($complete_time_windows_data[0] eq "") # если ошибка при чтении временных окон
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
		
		# если нет слотов то сразу выводим соответсвующий HTML
		if ($complete_time_windows_data[0] eq "notimeslots") 
		  {
			# заполняем всю линейку ночной температурой (он же цвет выкл)
			$timeline_html = $timeline_html."<img src='/i/night.png' height='16' width='".(144*2)."'></nobr>&nbsp;24 ч.</strong><br>";	
			$undertimeline_html = $undertimeline_html.$no_timewindows_day_msg;
		  }
		else # есть слоты
		  {
			# инициализируем хэши для сортировки 
			my %window_start = ();
			my %window_end = ();
			my %window_start_timeslot = ();
			
			# счетчик временных окон
			my $found_non_empty_timewindows_cnt = 0;
			
			# заносим данные тайм слотов в хэш
			foreach my $timeslot_data (@complete_time_windows_data)
				{
					# заносим в хэши время начала и конца временого окна, третий параметр (если есть) отбрасываем
					($window_start{$found_non_empty_timewindows_cnt},$window_end{$found_non_empty_timewindows_cnt}, undef) = split(/;/, $timeslot_data);
					
					# записываем время начала временного окна в секундах
					$window_start_timeslot{$found_non_empty_timewindows_cnt} = &hr_min_to_timeslot($window_start{$found_non_empty_timewindows_cnt});

					# сразу выходим если тайм слот на весь день
					last if ($window_start{$found_non_empty_timewindows_cnt} eq "00:00" and $window_end{$found_non_empty_timewindows_cnt} eq "24:00");
					
					# увеличиваем счетчик
					$found_non_empty_timewindows_cnt += 1;
				}
	  
			# выводим данные временных окон 
			
			# конец "предыдущего" временного окна = 0 для хронологически первого временного окна
			my $previous_window_end = 0;

			# поскольку временные окна не пересекаются то сортируем их порядок по началу каждого окна (по ***значениям*** ключей хэша %window_start_timeslot) 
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

					# и подпись к нему ".$img_name.".svg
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

# функция читает состояние всех включенных отопительных зон а также приготовления ГВ
# внутри себя заполняет глобальные хэши
# в случае ошибки прекращает выполнение и возвращает 1, если ошибок нет - то 0 

sub read_away_mode_state {

# читаем состояние режима "отсутствие" для отопительных зон

# счетчик отопительных зон
my $zone_number = 1;

# в цикле формируем html статуса по доступным отопительным зонам 
while ($zone_number <= 9)
  {
	# если зона доступна то читаем ее параметры
	if (&read_regulator_option("z".$zone_number."_present") eq "yes")
	  {
		# читаем код статуса для зоны
		my $zone_status_number = &get_zone_status_code($zone_number);	
	
		if ($zone_status_number eq "") # ошибка чтения 
		  {	
			return 1;
		  }
		
		# читаем имя зоны
		my $zone_name = &get_zone_name($zone_number);

		# если имя не пусто то добавляем скобки
		if ($zone_name ne "")
		  {
			$zone_name = "(".$zone_name.")";
		  }
				
		# если включен режим отсутствие 
		if ($zone_status_number eq "7") 
		  {
			# читаем дату и время завершения режима "отсутствие"
			my ($hr, $min, $day, $month, $year) = &get_away_mode_date_time($zone_number, "end");

			# если дата и время прочитались успешно (любой элемент массива не может быть пустым)
			if ($hr eq "")
			  {
				return 1;
			  }
			else # заполняем хэш и увеличиваем счетчик
			  {
				# увеличиваем счетчик
				$active_away_modes_cnt = $active_away_modes_cnt+1;
								
				# добавляем строку с состоянием режима 
				$away_mode_status_strings = $away_mode_status_strings."<p class='oktext'><input type='checkbox' name='".$zone_number."_selected' value='yes'><strong>&nbsp; отопительная зона $zone_number $zone_name</strong><br>режим активен<br>по $day.$month.$year, $hr:$min<br>поддерживаемая температура: ".&format_temperature(&get_zone_temp_in_away_mode($zone_number))."<sup>o</sup>C</p>";

				# разделитель
				$away_mode_status_strings = $away_mode_status_strings."<hr style='margin-bottom:2rem; margin-top:2rem'>";

				# заполняем соответствующий хэш
				$away_mode_status{$zone_number} = "active";
			  }
		  }				
		else # проверяем запланирован ли режим "отсутствие"
		  {
			# читаем данные по режиму 
			my ($mode_scheduled, $mode_start_date, $mode_start_time, $mode_end_date, $mode_end_time) = &check_away_mode_is_scheduled($zone_number, $reg_date, $reg_time);

			if ($mode_scheduled eq "") # ошибка чтения
			  {
				return 1;
			  }
			elsif ($mode_scheduled eq "yes") # заполняем хэш и увеличиваем счетчик
			  {
				# увеличиваем счетчик 
				$active_away_modes_cnt = $active_away_modes_cnt + 1;				
				
				# добавляем строку с состоянием режима 
				$away_mode_status_strings = $away_mode_status_strings."<p class='oktext'><input type='checkbox' name='".$zone_number."_selected' value='yes'><strong>&nbsp; отопительная зона $zone_number $zone_name</strong><br>режим запланирован<br>с $mode_start_date, $mode_start_time по $mode_end_date, $mode_end_time<br>поддерживаемая температура: ".&format_temperature(&get_zone_temp_in_away_mode($zone_number))."<sup>o</sup>C</p>";
		
				# разделитель
				$away_mode_status_strings = $away_mode_status_strings."<hr style='margin-bottom:2rem; margin-top:2rem'>";
		
				# заполняем соответствующий хэш
				$away_mode_status{$zone_number} = "scheduled";
			  }
		  } 

		# если режим не активен или не запланирован то выводим HTML для его включения
		if ($away_mode_status{$zone_number} eq "")
		  {
			# выставляем признак доступности для данной зоны
			$away_mode_status{$zone_number} = "available";			
			
			# увеличиваем счетчик доступных для активации зон
			$available_away_mode_zones_cnt = $available_away_mode_zones_cnt + 1;
			
			# добавляем строку с кодом для включения режима 
			$away_mode_activate_strings = $away_mode_activate_strings."<p><h5 style='margin-bottom:0rem;'><input type='checkbox' name='".$zone_number."_activate' value='yes'><strong>&nbsp; отопительная зона $zone_number $zone_name</strong></h5><label>температура в режиме ".'"отсутствие"'."</label><select name='".$zone_number."_away_temp'>".&generate_zone_temperature_selection_string_list_html(&get_zone_temp_in_away_mode($zone_number))."</select></p>";
		  }
	  }		
	
	# увеличиваем счетчик
	$zone_number += 1;
  }

# если есть приготовление горячей воды то добавляем его параметры
if (&read_regulator_option("hotwater_present") eq "yes")
  {
	# читаем код статуса для зоны
	my $zone_status_number = &get_zone_status_code("hwc");	

	if ($zone_status_number eq "") # ошибка чтения 
	  {	
		return 1;
	  }
	elsif ($zone_status_number eq "7") # включен режим отсутствие 
	  {
		# читаем дату и время завершения режима "отсутствие"
		my ($hr, $min, $day, $month, $year) = &get_away_mode_date_time("hwc", "end");

		# если дата и время прочитались успешно (любой элемент массива не может быть пустым)
		if ($hr eq "")
		  {
			return 1;
		  }
		else # заполняем хэши и увеличиваем счетчик
		  {
			$active_away_modes_cnt = $active_away_modes_cnt+1;
		  
			# добавляем строку с состоянием режима 
			$away_mode_status_strings = $away_mode_status_strings."<p class='oktext'><input type='checkbox' name='hwc_selected' value='yes'><strong>&nbsp; приготовление горячей воды</strong><br>режим активен<br>по $day.$month.$year, $hr:$min</p>";
			
			# разделитель
			$away_mode_status_strings = $away_mode_status_strings."<hr style='margin-bottom:2rem; margin-top:2rem'>";

			$away_mode_status{"hwc"} = "active";
		  }
	  }				
	else # проверяем запланирован ли режим "отсутствие"
	  {
		# читаем данные по режиму 
		my ($mode_scheduled, $mode_start_date, $mode_start_time, $mode_end_date, $mode_end_time) = &check_away_mode_is_scheduled("hwc", $reg_date, $reg_time);

		if ($mode_scheduled eq "") # ошибка чтения
		  {
			return 1;
		  }
		elsif ($mode_scheduled eq "yes") # заполняем хэши и увеличиваем счетчик
		  {
			$active_away_modes_cnt = $active_away_modes_cnt+1;

			$away_mode_status{"hwc"} = "scheduled";
			
			# добавляем строку с состоянием режима 
			$away_mode_status_strings = $away_mode_status_strings."<p class='oktext'><input type='checkbox' name='hwc_selected' value='yes'><strong>&nbsp; приготовление горячей воды</strong><br>режим запланирован<br>с $mode_start_date, $mode_start_time по $mode_end_date, $mode_end_time</p>";
			
			# разделитель
			$away_mode_status_strings = $away_mode_status_strings."<hr style='margin-bottom:2rem; margin-top:2rem'>";

		  }
	  } 

	# если режим не активен или не запланирован то выводим HTML для его включения
	if ($away_mode_status{"hwc"} eq "")
	  {
		# выставляем признак доступности для данной зоны
		$away_mode_status{"hwc"} = "available";	
				
		# увеличиваем счетчик доступных для активации зон
		$available_away_mode_zones_cnt = $available_away_mode_zones_cnt + 1;
		
		# добавляем строку с кодом для включения режима 
		$away_mode_activate_strings = $away_mode_activate_strings."<h5><input type='checkbox' name='hwc_activate' value='yes'><strong>&nbsp; приготовление горячей воды</strong></h5>";
	  }
  }		

return 0; 

}

#-----------------------------------------------------------------------------------

# функция читает желаемую температуру зоны в режиме "отсутствие"
# в случае ошибки возвращает "--"

sub get_zone_temp_in_away_mode {

# чтение входных параметров
my $this_zone_number = @_[0];

# читаем температуру из регулятора (т.к. может быть настроен сдвиг)
my $desired_temp = &return_empty_on_error(&ebusctl("read -f $regulator_busname z".$this_zone_number."HolidayTemp"));

# при ошибке выводим прочерки
if ($desired_temp eq "")
  {
	return "--";
  }

# убирем возврат строки
$desired_temp =~s /\x{0a}//g; 

return $desired_temp;

}

# --------------------------------------------------------------------------------

# функция читает температуру зоны 
# получает номер отопительной зоны и тип температуры (manual|night)
# возвращает пусто если ошибка

sub get_zone_temp {

# чтение входных параметров
my $zone_number = @_[0];
my $temp_type   = @_[1];

if ($zone_number  !~/^\d{1}$/)
  {
	return "";
  }

# инициализируем имя параметра
my $parameter_name = "";

# в зависимости от типа температуры формируем имя параметра
if ($temp_type eq "manual")
  {
	$parameter_name = "HeatingRoomTempDesiredManualControlled";
  }
elsif($temp_type eq "night")
  {
	$parameter_name = "SetBackTemp";
  }
else # неверный тип параметра
  {
	return "";
  }

# читаем температуру в ручном режиме
my $requested_temp = &return_empty_on_error(&ebusctl("read -f $regulator_busname z".$zone_number.$parameter_name));

# если мы получили значение то убираем возврат строки
if ($requested_temp ne "")
  {
	$requested_temp =~s /\x{0a}//g;
  }

return $requested_temp;

}

# --------------------------------------------------------------------------------

# функция возвращает HTML для выпадающих списков времени начала и окончания каждого временного окон а также выводит визуализацию временных окон по дням недели (повторяющийся код)   
# получает номер зоны и день недели, возвращет HTML временных окон для дня
# третьим параметром (опционально) получает флаг показа ссылки на день
# четвертым параметром (опционально) получает флаг показа элементов редактирования для временных окон

sub show_time_windows_for_zone_day {

# чтение входных параметров
my $this_zone_num  = @_[0];
my $week_day       = @_[1];
my $show_link      = @_[2];
my $show_edit_html = @_[3];

# html строк редактирования слотов
local $slot_edit_strings_html = "";

# изображение и сообщение если нет временных окон
my $no_timewindows_day_msg = '&nbsp;&nbsp;&nbsp;<strong>нет временных окон</strong></small><br>'; 

# читаем параметры временных окон для заданного дня
my @complete_time_windows_data = &get_time_windows_data ($this_zone_num, $week_day);

# по умолчанию не показываем ссылку
my $header_html = $rusweekdays{$week_day};

# если необходимо показать ссылку
if ($show_link)
  {
	$header_html = '<a href="/cgi-bin/webcontrol.cgi?exec=regulator&todo=managetimewindows&zone='.$this_zone_num.'&day='.$week_day.'&rnd='.$rnd.'" '.$link_pageloader_js.'>'.$rusweekdays{$week_day}.'</a>';
  }

# заголовок временных окон
my $timeline_html = '<p style="margin-bottom:0.8rem">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<strong>'.$header_html.'</strong></p>';
my $undertimeline_html = "";

# счетчик слотов
my $slot_cnt = 0;	

# обрабатываем полученные данные
if ($complete_time_windows_data[0] eq "") # если ошибка при чтении временных окон
  {
	$timeline_html = "<p class='errtext'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ошибка чтения временных окон $rusweekdaysshort{$week_day}</p>";
  }
else # получены корректные данные
  {
	# начинаем формирование html кода временной линейки и подписи к ней
	$timeline_html = $timeline_html."<small><strong><nobr>0 ч. ";
	$undertimeline_html = "";
	
	# если нет слотов то сразу выводим соответсвующий HTML
	if ($complete_time_windows_data[0] eq "notimeslots") 
	  {
		# заполняем всю линейку ночной температурой (он же цвет выкл)
		$timeline_html = $timeline_html."<img src='/i/night.png' height='16' width='".(144*2)."'></nobr>&nbsp;24 ч.</strong><br>";	
		$undertimeline_html = "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;".$no_timewindows_day_msg;
	  }
	else # есть слоты
	  {
		# инициализируем хэши для сортировки 
		my %window_start = ();
		my %window_end = ();
		my %window_start_timeslot = ();
		my %window_temp = ();
		
		# счетчик временных окон
		my $found_non_empty_timewindows_cnt = 0;
		
		# заносим данные тайм слотов в хэш
		foreach my $timeslot_data (@complete_time_windows_data)
			{
				# заносим в хэши время начала, конца временого окна и температуру
				($window_start{$found_non_empty_timewindows_cnt},$window_end{$found_non_empty_timewindows_cnt}, $window_temp{$found_non_empty_timewindows_cnt}) = split(/;/, $timeslot_data);
				
				# записываем время начала временного окна в секундах
				$window_start_timeslot{$found_non_empty_timewindows_cnt} = &hr_min_to_timeslot($window_start{$found_non_empty_timewindows_cnt});

				# температура внутри окна (используется только для записи в глобальный хэш)
				my $this_window_temp_value = $window_temp{$found_non_empty_timewindows_cnt}*1;
				
				# заполняем ГЛОБАЛЬНЫЙ хэш где ключи - значения температуры
				$timewindows_temp{$this_window_temp_value} = 1;
				
				# сразу выходим если тайм слот на весь день
				last if ($window_start{$found_non_empty_timewindows_cnt} eq "00:00" and $window_end{$found_non_empty_timewindows_cnt} eq "24:00");
				
				# увеличиваем счетчик
				$found_non_empty_timewindows_cnt += 1;
			}
  
		# выводим данные временных окон 
		
		# конец "предыдущего" временного окна = 0 для хронологически первого временного окна
		my $previous_window_end = 0;

		# поскольку временные окна не пересекаются то сортируем их порядок по началу каждого окна (по ***значениям*** ключей хэша %window_start_timeslot) 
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

				# и подпись к нему
				$undertimeline_html = $undertimeline_html."&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<img src='/i/day.png' width='10' height='10'>&nbsp;<strong>".$window_start{$key}."-".$window_end{$key}."&nbsp;&nbsp;&nbsp;<img src='/i/ssun.svg' height='10' wifth='10'>&nbsp;".$window_temp{$key}."<sup>o</sup>C</strong><br>";
				
				# если нужно сформировать строку редактирования слота
				if ($show_edit_html)
				  {  
					# номер слота
					local $slot_num = $slot_cnt+1;	
					
					local $slot_start_selection = "";
					local $slot_end_selection   = "";
					local $slot_temp_selection  = "";
					
					# если сохраняем временные окна и сообщение об ошибке не пустое то выводим значения
					# временных окон для редактирования не считанные из регулятора а полученные из формы
					if ($this_subaction eq "savetimewindows" and $err_message ne "")
					  {
						# получаем начало и конец слота и его температуру
						$slot_start_selection = &generate_time_selection_list_html(scalar $query->param("timeslot_start_".$slot_num));
						$slot_end_selection = &generate_time_selection_list_html(scalar $query->param("timeslot_end_".$slot_num));
						$slot_temp_selection = &generate_zone_temperature_selection_string_list_html(scalar $query->param("timeslot_temp_".$slot_num));
					  }
					else
					  {
						# получаем начало и конец слота и его температуру
						$slot_start_selection = &generate_time_selection_list_html(&hr_min_to_timeslot($window_start{$key}));
						$slot_end_selection = &generate_time_selection_list_html(&hr_min_to_timeslot($window_end{$key}));
						$slot_temp_selection = &generate_zone_temperature_selection_string_list_html($window_temp{$key});
					  }

					# добавляем строки для редактирования слота
					$slot_edit_strings_html = $slot_edit_strings_html.join("",&ssi_include($page_templates_dir."ctlv2_edit_day_timewindows_slot_edit_string.html"));
					
					# увеличиваем счетчик
					$slot_cnt += 1;
				  }
				
				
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

# если необходимо добавить HTML для редактирования
if ($show_edit_html)
  {  
	# добавляем строку для добавления нового окна только если окон меньше 12
	if ($slot_cnt < 12)
	  {
		# добавляем новый пустой слот
		local $slot_num = $slot_cnt+1;	
		
		my $this_tw_start = "";
		my $this_tw_end   = "";
		my $this_tw_temp  = "20";
		
		# если ошиибка то выводим данные из формы для нового слота
		if ($this_subaction eq "savetimewindows" and $err_message ne "")
		  {
			$this_tw_start = $query->param("timeslot_start_".$slot_num);
            $this_tw_end   = $query->param("timeslot_end_".$slot_num);
            $this_tw_temp  = $query->param("timeslot_temp_".$slot_num);
		  }
		
		local $slot_start_selection = &generate_time_selection_list_html($this_tw_start);
		local $slot_end_selection = &generate_time_selection_list_html($this_tw_end);
		local $slot_temp_selection = &generate_zone_temperature_selection_string_list_html($this_tw_temp);

		# добавляем строки для редактирования слота
		$slot_edit_strings_html = $slot_edit_strings_html.join("",&ssi_include($page_templates_dir."ctlv2_edit_day_timewindows_slot_edit_string.html"));
	  }
	
	# инициализируем HTML для копирования настроек временных окон
	local $copy_tw_html = "";
	
	# если нет ошибки выводим html для копирования времиенных окон
	if ($err_message eq "")
	  {
		# создаем список дней недели для копирования настроек 
		local $destination_day_options_html = &generate_destination_day_selection_strings_html($week_day);

		# фомируем значение перемкенной содержащей все временные окна текущего дня
		local $combined_cmd_string = join("|",@complete_time_windows_data);

		# формируем контрольную сумму
		my $session_token = (&get_userdetails_by_userid($CUID))[2]; 

		local $cmd_confirmation = hmac_md5_hex($combined_cmd_string.$session_token."twcmdconfvartext");

		# формируем HTML для копирования настрок
		$copy_tw_html = join("",&ssi_include($page_templates_dir."ctlv2_edit_day_timewindows_copytw.html"));
	  }
	return "<p>".$timeline_html.$undertimeline_html."</p>\n\n".$copy_tw_html.join("",&ssi_include($page_templates_dir."ctlv2_edit_day_timewindows_edit_table.html"));
  }

return "<p>".$timeline_html.$undertimeline_html."</p>\n\n";

}

# --------------------------------------------------------------------------------

# функция сохраняет временные окна для выбранной отопительной зоны и дня недели 
# получает номер зоны и день недели а также ССЫЛКУ НА УЖЕ ОТСОРТИРОВАННЫЙ МАССИВ команд для записи, возвращет пусто если сохранение прошло успешно
# если ошибка - возвращает HTML-текст ошибки
# если получает пустой массив то все временные окна выбранного дня удаляются

sub save_timewindows_for_zone_day {

# чтение входных параметров
my $this_zone_num             = @_[0];
my $day_of_week               = @_[1];
my $timewindows_cmd_array_ref = @_[2];

# сообщение об ошибке
my $save_err_msg = "";

# инициализируем команду удаления всех таймслотов
my $delete_time_windows_cmd = "";

# получаем количество таймслотов для записи (размер массива - количество слотов для записи)
my $number_of_slots_to_write = @{$timewindows_cmd_array_ref};

# если нет окон
if ($number_of_slots_to_write == 0)
  {
	# формируем команду для удаления всех временных окон дня
	$delete_time_windows_cmd = "0;0;00:00;00:00;0.0"; 
  }

# далее сама запись

# флаг успешной записи
my $successfull_writing = 1;

# eсли команда на очищение 
if ($delete_time_windows_cmd ne "")
  {
	my $result = &ebusctl("write $regulator_busname z".$this_zone_num."HTimer.".$weekdays{$day_of_week}.' "'.$delete_time_windows_cmd.'"');
	
	# если ошибка при записи
	if ($result ne "done\x{0a}")
	  {
		$successfull_writing = 0;
	  }
  }
else # если идет запись слотов
  {
	my $this_timeslot_number = 0;
	
	while ($this_timeslot_number < $number_of_slots_to_write)
	  {
	
		my $result = &ebusctl("write $regulator_busname z".$this_zone_num."HTimer.".$weekdays{$day_of_week}.' "'.$this_timeslot_number.";".$number_of_slots_to_write.";".${$timewindows_cmd_array_ref}[$this_timeslot_number].'"');
		
		# если ошибка при записи
		if ($result ne "done\x{0a}")
		  {
			$successfull_writing = 0;
			last;
		  }
	
		# увеличиваем счетчик
		$this_timeslot_number +=1 ;
	  }
  }

# если ошибка при записи
if ($successfull_writing == 0)
  {
	return "<p class='errtext'>Ошибка при записи временных окон</p>";
  }

# запись прошла успешно (возвращаем пусто)
return "";

}

#-----------------------------------------------------------------------------------

# для удобства код перенесен в функцию 
# код читает и проверяет параметры временных окон отопления (для одного дня) для последующего сохранения   
# в случае ошибки внутри себя записывает текст ошибки в глобальную переменную $err_message
# заполняет глобальный массив @write_timeslots_cmd_array каждый элемент которого = "время начала;время завершения;температура"
# если окон нет, то массив пустой

sub read_and_check_timewindows_params_for_saving {

# флаг пустых окон
my $all_emty = 1;

# счетчик по окнам
my $window_cnt = 1; 

# в цикле проверяем что все окна пусты (отсутствующие в форме окна будут по умолчанию пустыми)
while ($window_cnt < 13)
  {
	if ($query->param("timeslot_start_".$window_cnt) ne "" or $query->param("timeslot_end_".$window_cnt) ne "")
	  {
		$all_emty = 0;
		last;
	  }
	$window_cnt += 1;
  }

# если все 12 окон пусты то сразу выходим (массив окон пуст)
if ($all_emty)
  {
	return;
  }

# проверяем все окна на формат и если соответствует то добавляем в хэши
my $found_valid_windows = 0;	

my %timeslot_number = ();
my %timeslot_start = ();
my %timeslot_end = ();
my %timeslot_temp = (); 

# сбрасываем счетчик окон
$window_cnt = 1;

# в цикле добавляем окна - если ошибка то сразу выходим
while ($window_cnt < 13)
  {
	# если начало или конец окна не пустые  
	if ($query->param("timeslot_start_".$window_cnt) =~/^\d{1,3}$/ or $query->param("timeslot_end_".$window_cnt) =~/^\d{1,3}$/)
	  {
		# начало и конец окна валидные цифры и есть температура окна 
		if ($query->param("timeslot_start_".$window_cnt) =~/^\d{1,3}$/ and $query->param("timeslot_end_".$window_cnt) =~/^\d{1,3}$/ and $query->param("timeslot_temp_".$window_cnt) =~/^\d{1,2}(|\.0|\.5)$/)
		  {
			if (($query->param("timeslot_start_".$window_cnt)*1 - $query->param("timeslot_end_".$window_cnt)*1) >= 0)
			  {
				$err_message="<p class='errtext'>Время конца равно или раньше времени начала во временном окне $window_cnt</p>";
				last;
			  }

			if (($query->param("timeslot_end_".$window_cnt)*1 - $query->param("timeslot_start_".$window_cnt)*1) > 0)
			  {
				# если мы нашли потенциально правильные окна, то добавляем их в хэш
				$timeslot_start{$found_valid_windows} = $query->param("timeslot_start_".$window_cnt);
				$timeslot_end{$found_valid_windows} = $query->param("timeslot_end_".$window_cnt);
				$timeslot_temp{$found_valid_windows} = $query->param("timeslot_temp_".$window_cnt);
				
				# сохраняем номер таймслота для вывода в случае ошибки
				$timeslot_number{$found_valid_windows} = $window_cnt;
				
				# увеличиваем счетчик найденных окон
				$found_valid_windows += 1;	
			  }
		  }
		else
		  {
			$err_message="<p class='errtext'>Проверьте правильность введенных значений во временном окне $window_cnt</p>";
			last;
		  }
	  }					  
	# увеличиваем счетчик окон
	$window_cnt += 1;
  }

# если найдены потенциально правильные окна и нет ошибок то сортируем их по времени начала окна и проверяем их на пересечение
if ($found_valid_windows > 0 and $err_message eq "")
  {
	# инициализируем счетчики
	my $previous_timeslot_start = 0;
	my $previous_timeslot_end = 0;
	my $previous_timeslot_number = "";

	# индекс массива с командами для записи временных окон
	my $timeslots_cmd_array_index = 0;

	# поскольку временные окна не пересекаются то сортируем их порядок по началу каждого окна (по ***значениям*** ключей хэша %timeslot_start)
	# значение ключа - номер таймслота начала окна
	foreach my $key ( sort { $timeslot_start{$a} <=> $timeslot_start{$b} } keys %timeslot_start)
	  {
		if ($timeslot_start{$key}*1 - $previous_timeslot_end < 0)
		  {
			$err_message="<p class='errtext'>Временные окна ".$previous_timeslot_number." и ".$timeslot_number{$key}." не должны пересекаться!</p>";
			last;
		  }
			
		$previous_timeslot_start = $timeslot_start{$key}*1;
		$previous_timeslot_end = $timeslot_end{$key}*1;
		$previous_timeslot_number = $timeslot_number{$key};
		
		# добавляем сформированную команду на запись в массив		
		$write_timeslots_cmd_array[$timeslots_cmd_array_index] = &timeslot_to_hr_min($previous_timeslot_start).";".&timeslot_to_hr_min($previous_timeslot_end).";".$timeslot_temp{$key};
		
		# увеличиваем индекс массива
		$timeslots_cmd_array_index += 1;
	  }
  }

# если ошибка то обнуляем массив со слотами
if ($err_message ne "")
  {
	@write_timeslots_cmd_array = ();
  }

return;

}

# --------------------------------------------------------------------------------

# функция создает html код строк выбора дней недели для копирования настроек временных окон
# получает текущий день недели и исключает его из списка  

sub generate_destination_day_selection_strings_html {

# чтение входных параметров
my $current_day_num = @_[0];

my $options_html = "";

foreach my $tmp_day_num ( sort { $a <=> $b } keys %rusweekdays)
  {
	# пропускаем текущий день 
	if ($tmp_day_num ne $current_day_num)
	  {
		# добавляем строку опций
		$options_html = $options_html.'<option value="'.$tmp_day_num.'">'.$rusweekdays{$tmp_day_num}."</option>\n";
	  }
  }

return $options_html;

}

# --------------------------------------------------------------------------------

# функция обновляет желаемую температуру для всех настроенных временных окон недели
# получает номер отопительной зоны и новую температуру 
# возвращает результат проведенной операции в html формате

sub update_all_timewindows_temp_for_zone {

# чтение входных параметров
my $this_zone_number = @_[0];
my $this_new_temp    = @_[1];

# инициализируем день недели (1-пнд. 7-вск.)
my $day_number = 1;

# счетчик дней без временных окон
my $days_without_tw_count = 0;

# цикл по всем дням недели
while ($day_number < 8)
  {
	# очищаем массив с данными временных окон
	@complete_time_windows_data_for_writing = ();
	
	# читаем временные окна для текущей зоны и дня недели  
	my @complete_time_windows_data_for_writing = &get_time_windows_data ($this_zone_number, $day_number);
  
	# если окон нет то увеличиваем счетчик дней без окон и переходим к следующему дню 
	if ($complete_time_windows_data_for_writing[0] eq "notimeslots")
	  {
		# увеличиваем счетчик дней без временных окон
		$days_without_tw_count +=1;
		
		# увеличиваем счетчик дней недели
		$day_number +=1;
		
		next;
	  }

	# если ошибка при чтении временных окон то выходим
	if ($complete_time_windows_data_for_writing[0] eq "") 
	  {
		return "<p class='errtext'>Не удалось прочитать текущие настройки временных окон для изменения температуры</p>";
	  }

	# внутри массива заменяем температуру для каждого временного окна текущего дня
	foreach my $timewindow (@complete_time_windows_data_for_writing)
	  {
		# заменяем температуру (идет после последней точки с запятой)
		if ($timewindow =~/^(\d{2}:\d{2});(\d{2}:\d{2});\d{1,2}\.\d$/) 
		  {
			# температура либо целое число, либо заканчивается на .5
			$timewindow = $1.";".$2.";".$this_new_temp;
		  }	
	  }

	# записываем временные окна с новой температурой обратно - если были ошибки при записи то $err_message будет не пусто
	my $err_message = &save_timewindows_for_zone_day($this_zone_number, $day_number, \@complete_time_windows_data_for_writing);
	
	# если ошибка записи то выходим из цикла
	if ($err_message ne "")
	  {
		return $err_message;
	  }

	# увеличиваем счетчик дней недели
	$day_number +=1;
  }

# если все дни недели без временых окон то выводим соответствующее сообщение
if ($days_without_tw_count > 6)
  {
	return "<p><img src='/i/info.svg' style='vertical-align:middle' height='14' width='14'>&nbsp;<strong>настроеные временные окна для дней недели отсутствуют</strong></p>";
  }

return "<p class='oktext'><img src='/i/ok.svg' height='12' width='16'>&nbsp;<strong>обновление температуры всех временных окон прошло успешно</strong></p>";

}

#-----------------------------------------------------------------------------------

# функция создает html код строк выбора желаемой температуры внутри временного окна (для отопительных зон)
# если получает значение температуры то выбирает его  

sub generate_zone_window_temperature_selection_html {

# чтение входных параметров
my $select_temperature = @_[0];

my $options_html = "";
my $temperature = 5;
my $default_selected = " selected";

while ($temperature <= 30)
  {
	my $selected = "";
	my $selected_sign = "";
	
	# если температура совпадает то выбираем значение
	if ($select_temperature ne "" and $temperature == ($select_temperature*1))
	  {
		# выбираем
		$selected = " selected";
		
		# добавляем признак выделения
		$selected_sign = " - текущая";
		
		# снимаем флаг отсутствия 
		$default_selected = "";
	  }
	# добавляем строку опций
	$options_html = $options_html.'<option value="'.$temperature.'"'.$selected.">".sprintf("%.1f",$temperature).$selected_sign."</option>\n";
	
	# увеличиваем температуру
	$temperature += 0.5;
  }

# добавляем пункт когда значение не выбрано 
$options_html = "<option value=''".$default_selected.">выберите значение</option>\n".$options_html;

return $options_html;

}

# --------------------------------------------------------------------------------
