# файл содержащий все общие подпрограммы и данные необходимые для управления данным регулятором
# VRC700 любого поколения

# хэш из режимов работы зоны
$zone_operation_mode{0} = "ВЫКЛ";
$zone_operation_mode{1} = "АВТО";
$zone_operation_mode{2} = "ДЕНЬ";
$zone_operation_mode{3} = "НОЧЬ";

# хэш из специальных режимов работы
$zone_sfmode{1} = "1х проветривание";
$zone_sfmode{2} = "вечеринка";
$zone_sfmode{3} = "Quick Veto";
$zone_sfmode{4} = "один день не дома";
$zone_sfmode{5} = "один день дома";
$zone_sfmode{6} = "1х загрузка накопителя";

# глобальные режимы регулятора
$zone_sfmode{"off"} = "система ВЫКЛ.";
$zone_sfmode{"daysathome"} = "я дома";
$zone_sfmode{"daysaway"} = "отсутствие";

# хэш из имен иконок для режимов работы зоны
$zone_operation_mode_icon{0} = "off.svg";
$zone_operation_mode_icon{2} = "sun_filled.svg";
$zone_operation_mode_icon{3} = "moon.svg";

# хэш из режимов работы ГВС
$hwc_operation_mode{0} = "ВЫКЛ";
$hwc_operation_mode{1} = "АВТО";
$hwc_operation_mode{2} = "ВКЛ";

# хэш из имен иконок для режимов работы зоны
$hwc_operation_mode_icon{0} = "off.svg";
$hwc_operation_mode_icon{2} = "tap.svg";
$hwc_operation_mode_icon{3} = "tap_no_water.svg";


# тип контура
# 0=inactive;1=mixer;2=fixed;3=hwc;4=returnincr;5=pool;6=circulation,
$hc_type{0} = "выключен";
$hc_type{1} = "отопление";
$hc_type{2} = "фикс. значение";
$hc_type{3} = "ГВС";
$hc_type{4} = "обратная линия";
$hc_type{5} = "бассейн";
$hc_type{6} = "циркуляция";


# хэш с шаблонами команд для телеграм бота {название_команды}=регулятное выражение для ее поиска в тексте запроса к боту
# команды специфические для управления данным типом регулятора
$bot_commands{"daysaway"} = qr/^отпуск [0-9]{1,2}\.[0-9]{1,2}\.[0-9]{4}(| температура [0-9]{1,2}(|\.5|,5))$/;
$bot_commands{"off"} = qr/^система выкл$/;
$bot_commands{"offactiveglobalmode"} = qr/^обычный режим$/;
$bot_commands{"params"} = qr/^параметры$/;
$bot_commands{"report"} = qr/^отч(е|ё)т$/;

# хэши для генерации справки по командам бота (специфичным для данного регулятора)
# индекс начинается с 5 (т.к. четыре команды уже добавлены в этот хэш в файле config.cgi)
# сортировка при выводе справки идет по индексу
$bot_commands_help_cmdname{5} = "система выкл";
$bot_commands_help_cmddesc{5} = 'Активирует режим "система выкл. защита от замерзания активна". Если в момент активации данного режима был активен другой специальный режим или было запланировано выполнение других специальных режимов, то режим не включится, и будет выведено соответствующее предупреждение. Чтобы отменить запланированные специальные режимы воспользуйтесь веб-интерфейсом. Для включения системы используйте команду "обычный режим".';

$bot_commands_help_cmdname{6} = "отпуск ДД.ММ.ГГГГ\nотпуск ДД.ММ.ГГГГ температура Х";
$bot_commands_help_cmddesc{6} = 'Активирует режим "Планирование дней не дома (отсутствие)" по указанную в формате ДД.ММ.ГГГГ дату (включительно). В этом режиме во всех отопительных зонах поддерживается температура Х (вводится как однозначное или двузначное число в диапазоне от 5 до 30 с шагом 0.5 градуса, (можно использовать как точку так и запятую т.е. значения 18.5 и 18,5 будут правильно распознаны, целые значения вводятся без .0 или ,0 на конце). Если температура не указана, то применяется последнее использованное значение для данного режима, сохраненное в регуляторе. Если в момент активации данного режима был активен другой специальный режим или интервал выполнения режима пересекается с другим специальным режимом, то режим не включается и выводится предупреждение.';

$bot_commands_help_cmdname{7} = "обычный режим";
$bot_commands_help_cmddesc{7} = 'Отменяет любой текущий специальный режим, если он активен, в противном случае ничего не делает. Отмена запланированных специальных режимов, неактивных во время выполнения данной команды не производится. Также данная команда используется для включения системы (отмены режима "система выкл. защита от замерзания активна").';

$bot_commands_help_cmdname{8} = "параметры";
$bot_commands_help_cmddesc{8} = 'Выводит информацию о параметрах системы аналогичную той, что представлена в веб-интерфейсе на странице "Параметры". Также выводятся настроенные пользователем параметры, представленные на этой странице.';

$bot_commands_help_cmdname{9} = "отчет\nотчёт";
$bot_commands_help_cmddesc{9} = 'Выполняет команды "статус" и "параметры" и возвращет объединенный ответ от этих команд.';


# хэши с именами и описанием действий, доступных при срабатывнии внешнего контакта
# действия специфичны для данного регулятора
# идентификатор действия - целое число, начинается с 1
$ext_contact_action_nametext{1} = "блокировка ГВС";
$ext_contact_action_desctext{1} = 'ПРИ ИСПОЛЬЗОВАНИИ ДАННОГО ДЕЙСТВИЯ СЛЕДУЕТ ИЗБЕГАТЬ ВКЛЮЧЕНИЯ ЛЮБЫХ ГЛОБАЛЬНЫХ РЕЖИМОВ РАБОТЫ РЕГУЛЯТОРА! Работа данного действия зависит от режима в котором находится регулятор. Если допускается текущим режимом работы регулятора, то при замыкании управляющего контакта режим приготовления горячей воды (ГВ), устанавливается в ВЫКЛ. Если при этом был активен один из специальных зональных режимов приготовления ГВ (1x загрузка накопителя, вечеринка и т.д.), то он выключается. При последующем размыкании управляющего контакта, в зависимости от настроек действия либо восстанавливается режим приготовления ГВ, действоваший на момент замыкания контакта, либо не производится никаких действий. Если при восстановлении режима приготовления ГВ был активен один из специальных зональных режимов приготовления ГВ (1x загрузка накопителя, вечеринка и т.д.), то он выключается. Во время действия режима блокировки ГВ (управляющий контакт замкнут) происходит проверка состояния приготовления ГВ, и если обнаруживается что приготовление ГВ включено, то производится попытка выключения ГВ с отправкой соответствующего уведомления.';



# получаем имя регулятора для чтения и записи - глобальная переменная
$regulator_busname = &read_regulator_option("circuitname");

# если значение прочлось без ошибок (т.е. не пусто)
if ($regulator_busname ne "")
  {
	# сразу формируем нужную опцию ebusctl	
    $regulator_busname = "-c ".$regulator_busname;
  }

# получаем имя теплогенератора для чтения и записи - глобальная переменная
$heater_busname = &read_regulator_option("heatercircuitname");

# если значение прочлось без ошибок (т.е. не пусто)
if ($heater_busname ne "")
  {
	# сразу формируем нужную опцию ebusctl	
    $heater_busname = "-c ".$heater_busname;
  }

# если мы в ознакомительном режиме то выводим соответствующее предупреждение
if ($eval_limitation == 1)
  {
	$zone_limitation_html = '<p class="errtext"><small><img src="/i/error.svg" height="12" width="12">&nbsp;&nbsp;<strong>ОГРАНИЧЕНИЕ ОЗНАКОМИТЕЛЬНОЙ ВЕРСИИ</strong><br>Независимо от количества отмеченных ниже зон, в программе будет доступна только одна из выбранных зон (имеющая наименьший номер).</small></p>';
	$hc_limitation_html = '<p class="errtext"><small><img src="/i/error.svg" height="12" width="12">&nbsp;&nbsp;<strong>ОГРАНИЧЕНИЕ ОЗНАКОМИТЕЛЬНОЙ ВЕРСИИ</strong><br>Независимо от количества отмеченных ниже контуров, в программе будет доступен только один из выбранных контуров (имеющий наименьший номер).</small></p>';
  }

# ================== тут кончается сказка и начинается чистая правда (sub begin) ====================

# функция читает имя отопительной зоны - получает ее номер
# возвращает имя зоны или пусто если ошибка

sub get_zone_name {

# чтение входных параметров
my $zone_number = @_[0];

if ($zone_number  !~/^[0-9]{1}$/)
  {
	return "";
  }

my $zone_name = "";

# читаем имя зоны
# есть два варианта - длинное имя 2х5 символов из двух регистров или 1х6 символов из shortname (тогда второй регистр zname2 при опросе дает ошибку)

# сначала читаем второй сегмент имени
my $zone_name2 = &ebusctl("read -f $regulator_busname z".$zone_number."name2");
$zone_name2 = &return_empty_on_error($zone_name2); 

if ($zone_name2 eq "") # если имя зоны не больше 6 символов
  {
	# читаем короткое имя зоны
	$zone_name = &ebusctl("read -f $regulator_busname z".$zone_number."Shortname");

	# пусто если ошибка
	$zone_name = &return_empty_on_error($zone_name); 

	if ($zone_name eq "") 
      {
		return "";
	  }

	# убирем возврат строки из имени зоны
	$zone_name =~s /\x{0a}//g;

	# убираем последние пробелы
	$zone_name =~ s/ +$//g;

	# убираем первые пробелы
	$zone_name =~ s/^ +//g;

	return $zone_name;
  }
else # имя зоны больше 6 символов
  {
	# читаем первый сегмент
	my $zone_name1 = &ebusctl("read -f $regulator_busname z".$zone_number."name1");
	$zone_name1 = &return_empty_on_error($zone_name1); 
  
  	# убирем возврат строки из первого и второго сегмента имени зоны
	$zone_name1 =~s /\x{0a}//g;
	$zone_name2 =~s /\x{0a}//g;  
  
	# убираем начальные пробелы из первого сегмента и конечные пробелы из второго сегмента
	$zone_name2 =~ s/ +$//g;
	$zone_name1 =~ s/^ +//g; 

	# формируем полное имя зоны 
	$zone_name = $zone_name1.$zone_name2;
  }

return $zone_name;

}

#-----------------------------------------------------------------------------------

# функция читает статус отопительного контура
# получает номер контура
# возвращает пусто если ошибка

sub get_hc_status {


# чтение входных параметров
my $hc_number = @_[0];

if ($hc_number  !~/^[0-9]{1}$/)
  {
	return "";
  }

# читаем статус контура
my $hc_status = &ebusctl("read -f $regulator_busname Hc".$hc_number."Status");

# убирем возврат строки
$hc_status =~s /\x{0a}//g;

# делаем пусто если ошибка 
$hc_status = &return_empty_on_error($hc_status); 

return $hc_status;

}

#-----------------------------------------------------------------------------------

# функция создает html код строк с температурой в поле выбора желаемой температуры (для отопительной зоны)
# если получает значение температуры то помечает его как выбранное  

sub generate_zone_temperature_selection_string_list_html {

# чтение входных параметров
my $current_temperature = @_[0];

if ($current_temperature !~/^[0-9]{1,2}(\.5)?$/)
  {
	return "";
  }

my $options_html = "";
my $temperature = 5;

while ($temperature <= 30)
  {
	my $selected = "";
	my $selected_sign = "";
	
	# если температура совпадает то выбираем значение
	if ($temperature == ($current_temperature*1))
	  {
		# добавляем в меню выбранные зоны
		$selected = " selected";
		$selected_sign = " - текущая";
	  }
	# добавляем строку опций
	$options_html = $options_html.'<option value="'.$temperature.'"'.$selected.">".sprintf("%.1f",$temperature).$selected_sign."</option>\n";
	
	# увеличиваем температуру
	$temperature += 0.5;
  }

return $options_html;

}

# --------------------------------------------------------------------------------

# функция создает html код строк для выбора времени для временных окон 0-24 с интервалом 10 мин
# если получает не 0 и не пустой таймслот то выбирает его

sub generate_time_selection_list_html {

my $selected_timeslot = @_[0];

if ($selected_timeslot !~/^[0-9]+$/)
  {
	$selected_timeslot = "";
  }
my $options_html = "";
my $timeslot = 0;
my $time = 0;


while ($time <= 1440)
  {
	my $hour = int($time/60);
	my $min = $time - ($hour*60); 

	my $this_selected = "";

	if ($timeslot == $selected_timeslot and $selected_timeslot ne "")
	  {
		$this_selected = " selected";
	  }

	# добавляем строку опций
	$options_html = $options_html.'<option value="'.$timeslot.'"'.$this_selected.'>'.sprintf("%02d",$hour).":".sprintf("%02d",$min)."</option>\n";

	# увеличиваем время и номер интервала
	$time += 10;
	$timeslot += 1;
  }

return $options_html;

}

# --------------------------------------------------------------------------------

# функция читает дневную и ночную температуру для зоны и возвращает их как массив (day,night)
# получает номер отопительной зоны
# возвращает ("","") если ошибка

sub get_zone_daynight_temp {

# чтение входных параметров
my $zone_number = @_[0];

if ($zone_number  !~/^[0-9]{1}$/)
  {
	return ("","");
  }

# читаем дневную температуру
my $day_temp = &ebusctl("read -f $regulator_busname z".($zone_number*1)."DayTemp");

# убирем возврат строки из имени зоны
$day_temp =~s /\x{0a}//g;

# если мы получили невалидное значение то возвращаем пусто
if ($day_temp ne "" and (substr($day_temp,0,4)) eq "ERR:")
  {
	$day_temp = "";
  }

# читаем ночную температуру
my $night_temp = &ebusctl("read -f $regulator_busname z".($zone_number*1)."NightTemp");

# убирем возврат строки из имени зоны
$night_temp =~s /\x{0a}//g;

# если мы получили невалидное значение то возвращаем пусто
if ($night_temp ne "" and (substr($night_temp,0,4)) eq "ERR:")
  {
	$night_temp = "";
  }

return ($day_temp,$night_temp);

}

#-----------------------------------------------------------------------------------

# функция возвращает временные окна для отопительных зон, программ приготовления ГВС и программ циркуляции как строку из 6 элементов (from1:to1;;;;;from3:to3)
# получает тип отопительной зоны и день недели: 1-пнд. 7-вск.
# возвращает ";;;;;" если ошибка

sub get_time_windows {

# чтение входных параметров
my $this_zone_type = @_[0];
my $week_day       = @_[1];

$regulator_zone_name = "";

# в зависимости от типа зоны читаем разные переменные регулятора
if ($this_zone_type =~/^[0-9]{1}$/)
  {
	$regulator_zone_name = "z".($this_zone_type*1)."Timer.";
  }
elsif ($this_zone_type eq "hwc")
  {
	$regulator_zone_name = "hwcTimer.";
  }
elsif ($this_zone_type eq "circ")
  {
	$regulator_zone_name = "ccTimer.";
  }
else
  {
	return (";;;;;");
  }

# проверям формат дня недели
if ($week_day !~/^(1|2|3|4|5|6|7)$/)
  {
	return (";;;;;");
  }

# читаем временные окна 
my $time_windows = &ebusctl("read -f $regulator_busname ".$regulator_zone_name.$weekdays{$week_day});

# убирем возврат строки из ответа
$time_windows =~s /\x{0a}//g;

# если мы получили невалидное значение то возвращаем пусто
if ($time_windows ne "" and (substr($time_windows,0,4)) eq "ERR:")
  {
	return (";;;;;");
  }

# как выяснилось 24:00 при записи в регулятор дает вывод -:-
# производим обратную операцию
$time_windows =~s /-:-/24:00/g;

return $time_windows;

}

#-----------------------------------------------------------------------------------

# функция читает желаемую температуру горячей воды
# возвращает пусто если ошибка

sub get_hwc_temp {

# читаем желаемую температуру ГВС
my $hwc_temp = &ebusctl("read -f $regulator_busname HwcTempDesired");

# убирем возврат строки
$hwc_temp =~s /\x{0a}//g;

# если мы получили невалидное значение то возвращаем пусто
if ($hwc_temp ne "" and (substr($hwc_temp,0,4)) eq "ERR:")
  {
	$hwc_temp = "";
  }

return $hwc_temp;

}

#-----------------------------------------------------------------------------------

# функция создает html код строк с температурой в поле выбора желаемой температуры ГВС
# если получает значение температуры то помечает его как выбранное  

sub generate_hwc_temperature_selection_string_list_html {

# чтение входных параметров
my $current_temperature = @_[0];

if ($current_temperature !~/^[0-9]{2}$/)
  {
	return "";
  }

my $options_html = "";
my $temperature = 35;

while ($temperature <= 70)
  {
	my $selected = "";
	my $selected_sign = "";
	
	# если температура совпадает то выбираем значение
	if ($temperature == ($current_temperature*1))
	  {
		# добавляем в меню выбранные зоны
		$selected = " selected";
		$selected_sign = " - текущая";
	  }
	# добавляем строку опций
	$options_html = $options_html.'<option value="'.$temperature.'"'.$selected.">".sprintf("%.1f",$temperature).$selected_sign."</option>\n";
	
	# увеличиваем температуру
	$temperature += 1;
  }

return $options_html;

}

# --------------------------------------------------------------------------------

# функция читает текущий статус ошибки регулятора и теплогенератора и возвращает соответствующий html

sub check_current_system_error_status {

# html c сообщениями об ошибках
my @error_html_array = ();

# заголовок ошибки
my $error_header = "<img src='/i/error.svg' height='13' width='13'>&nbsp;";

# читаем текущий статус ошибки котла
my $heater_err_status = &read_equipment_error_status("heater");

# читаем текущий статус ошибки регулятора
my $regulator_err_status = &read_equipment_error_status("regulator");

### debug ###
#$heater_err_status = 86; # "error"; #86;
#$regulator_err_status = 1219;


# проверяем состояние ошибки регулятора
if ($regulator_err_status =~ /^[0-9]+$/) # есть код ошибки регулятора
  {
	my $regulator_error_code_description = "расшифровка кодов ошибок регулятора недоступна";
	
	# подключаем файл с кодами ошибок регулятора
	eval {require $webserver_root_dir."cgi-bin/db/700_errcodes.cgi";};

	# если есть расшифровка кода ошибки
	if ($regulator_error_codes{($regulator_err_status*1)} ne "")
	  {
		# получаем код состояния
		$regulator_error_code_description = "Код ошибки регулятора: ".$regulator_err_status."\\n".$regulator_error_codes{($regulator_err_status*1)};
	  }	
	
	# заносим html ошибки в массив
	push(@error_html_array, $error_header."ошибка регулятора: <a href=".'"'."javascript:alert('$regulator_error_code_description');".'"'." class='errtext' style='text-decoration:underline'>".$regulator_err_status."</a>"); 
	
  }
elsif ($regulator_err_status ne "ok") # ошибка чтения состояния регулятора
  {
	# заносим html ошибки в массив
	push(@error_html_array, $error_header."ошибка чтения данных регулятора");
  }


# проверяем состояние ошибки теплогенератора (подключенного к шине напрямую)
if ($heater_err_status =~ /^[0-9]+$/) # есть код ошибки теплогенератора 
  {
	my $error_code_description = "Теплогенератор 1\\nрасшифровка кодов ошибок недоступна";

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
			# получаем код ошибки
			$error_code_description = "Ошибка теплогенератора 1\\nКод: F.".$heater_err_status."\\n".$err_code_text_description;
		  }		
	  }

	# заносим html ошибки в массив
	push(@error_html_array, $error_header."ошибка теплогенератора 1: <a href=".'"'."javascript:alert('$error_code_description');".'"'." class='errtext' style='text-decoration:underline'>F.".$heater_err_status."</a>");
  }
elsif ($heater_err_status ne "ok") # ошибка чтения состояния теплогенератора
  {
	# заносим html ошибки в массив
	push(@error_html_array, $error_header."ошибка чтения данных теплогенератора 1");
  }


# читаем в цикле ошибки настроенных теплогенераторов каскада


# организуем цикл по всем возможным условным адресам
for (my $this_rel_addr = 2; $this_rel_addr <= 8; $this_rel_addr+=1)
  {
	# читаем тип теплогенератора из БД (если есть)
	my $heater_series_code = &read_regulator_option("cascade_heater_".$this_rel_addr);

	# если в БД уже есть тип теплогенератора (т.е. он настроен)
	if ($heater_series_code ne "") 
	  {
		# читаем код ошибки теплогенератора в каскаде
		my $cascade_heater_err_status = &read_cascade_heater_error_status($this_rel_addr);

		# проверяем состояние ошибки теплогенератора в каскаде
		if ($cascade_heater_err_status =~ /^[0-9]+$/) # есть код ошибки теплогенератора 
		  {
			my $error_code_description = "Теплогенератор ".$this_rel_addr."\\nрасшифровка кодов ошибок недоступна";
			
			# если артикул опознан
			if ($heater_series_code ne "*supported")
			  {
				# читаем расшифровку кода ошибки (если есть)
				my $err_code_text_description = &get_heater_error_description_by_family_errcode($heater_series_code, $cascade_heater_err_status);
		
				# если есть расшифровка
				if ($err_code_text_description ne "")
				  {
					# получаем код состояния
					$error_code_description = "Ошибка теплогенератора ".$this_rel_addr."\\nКод: F.".$cascade_heater_err_status."\\n".$err_code_text_description;
				  }		
			  }

			# заносим html ошибки в массив
			push(@error_html_array, $error_header."ошибка теплогенератора ".$this_rel_addr.": <a href=".'"'."javascript:alert('$error_code_description');".'"'." class='errtext' style='text-decoration:underline'>F.".$cascade_heater_err_status."</a>");
		  }
		elsif ($cascade_heater_err_status ne "ok") # ошибка чтения состояния теплогенератора
		  {
			# заносим html ошибки в массив
			push(@error_html_array, $error_header."ошибка чтения данных теплогенератора ".$this_rel_addr);
		  }
	  }
  }


# подводим итоги - если массив сообщений об ошибках пуст (нет ошибок)
if (scalar @error_html_array == 0)
  {
	return "<p class='oktext' style='margin-bottom:1.1rem'><img src='/i/ok.svg' height='12' width='16'>&nbsp;<strong>система работает нормально</strong></p>";
  }
else # выводим все сообщения об ошибках
  {
	return "<p class='errtext' style='margin-bottom:1.1rem'><strong>".join("<br>",@error_html_array)."</strong></p>";
  }
 
}

# --------------------------------------------------------------------------------

# функция читает текущий статус ошибки регулятора и теплогенератора для телеграм бота и возвращает соответствующий текст
# никаких параметров не получает

sub check_current_system_error_status_for_tlgbot {

# текст c сообщениями об ошибках
my $error_text = "";

# читаем текущий статус ошибки котла
my $heater_err_status = &read_equipment_error_status("heater");

# читаем текущий статус ошибки регулятора
my $regulator_err_status = &read_equipment_error_status("regulator");

### debug ###
#$heater_err_status = 86; # "error"; #86;
#$regulator_err_status = 1219;


# проверяем состояние ошибки регулятора
if ($regulator_err_status =~ /^[0-9]+$/) # есть код ошибки регулятора
  {
	# подключаем файл с кодами ошибок регулятора
	eval {require $webserver_root_dir."cgi-bin/db/700_errcodes.cgi";};

	# если есть расшифровка кода ошибки
	if ($regulator_error_codes{($regulator_err_status*1)} ne "")
	  {
		$regulator_err_status = $regulator_err_status." - <i>".$regulator_error_codes{($regulator_err_status*1)}."</i>";
	  }
	# добавляем текст текущей ошибки
	$error_text = $error_text."Ошибка регулятора: ".$regulator_err_status."\n\n"; 
  }
elsif ($regulator_err_status ne "ok") # ошибка чтения состояния регулятора
  {
	# добавляем текст текущей ошибки
	$error_text = $error_text."Ошибка чтения данных регулятора\n\n";
  }


# проверяем состояние ошибки теплогенератора (подключенного к шине напрямую)
if ($heater_err_status =~ /^[0-9]+$/) # есть код ошибки теплогенератора 
  {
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
	# добавляем текст текущей ошибки
	$error_text = $error_text."Ошибка теплогенератора 1: F".$heater_err_status."\n\n";
  }
elsif ($heater_err_status ne "ok") # ошибка чтения состояния теплогенератора
  {
	# добавляем текст текущей ошибки
	$error_text = $error_text."Ошибка чтения данных теплогенератора 1\n\n";
  }

# читаем в цикле ошибки настроенных теплогенераторов каскада

# организуем цикл по всем возможным условным адресам
for (my $this_rel_addr = 2; $this_rel_addr <= 8; $this_rel_addr+=1)
  {
	# читаем тип теплогенератора из БД (если есть)
	my $heater_series_code = &read_regulator_option("cascade_heater_".$this_rel_addr);

	# если в БД уже есть тип теплогенератора (т.е. он настроен)
	if ($heater_series_code ne "") 
	  {
		# читаем код ошибки теплогенератора в каскаде
		my $cascade_heater_err_status = &read_cascade_heater_error_status($this_rel_addr);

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
			$error_text = $error_text."Ошибка теплогенератора ".$this_rel_addr.": F".$cascade_heater_err_status."\n\n";
		  }
		elsif ($cascade_heater_err_status ne "ok") # ошибка чтения состояния теплогенератора
		  {
			# добавляем текст текущей ошибки
			$error_text = $error_text."Ошибка чтения данных теплогенератора ".$this_rel_addr."\n\n";
		  }
	  }
  }

return $error_text;
 
}

#-----------------------------------------------------------------------------------

# функция читает текущий глобальный режим регулятора (отсутствие, присутствие, система выкл)
# получает текущую дату регулятора
# возвращает условный код режима(off|daysathome|daysaway), второй переменной возвращает дату окончания режима (если есть), 
# в случае если ни один из режимов не активирован возвращает "none","" 
# при ошибке возвращает "",""

sub check_regulator_global_mode {

# подключаем модуль проверки дат
use Date::Pcalc qw( check_date Delta_Days );

# сначала проверяем не выключена ли система
my $system_off = &ebusctl("read -f -n $regulator_busname GlobalSystemOff");

# если ошибка то пусто
$system_off = &return_empty_on_error($system_off);

# убирем возврат строки
$system_off =~s /\x{0a}//g;

if ($system_off eq "")
  {
	return "","";
  }

if ($system_off eq "1")
  {
	return "off","";
  }

# если мы тут значит нет режима "система выкл"

# чтение входных параметров
my $regulator_date = @_[0];

# получаем день месяц год
my ($reg_day,$reg_month,$reg_year) = split(/\./, $regulator_date );

# проверяем правильность даты регулятора
if (check_date($reg_year,$reg_month,$reg_day) != 1)
  {
	return "","";
  }

# читаем даты режима "планирование дней дома" (этот режим имеет приоритет над режимом "планирование дней НЕ дома")

# дата конца режима
my $daysathome_end_date = &ebusctl("read -f $regulator_busname BankHolidayEndPeriod");

# убирем возврат строки
$daysathome_end_date =~s /\x{0a}//g;

# получаем день месяц год конца режима "планирование дней дома" 
my ($daysathome_end_day,$daysathome_end_month,$daysathome_end_year) = split(/\./, $daysathome_end_date );

# проверяем правильность даты
if (check_date($daysathome_end_year,$daysathome_end_month,$daysathome_end_day) != 1)
  {
	return "","";
  }

# дата начала режима
my $daysathome_start_date = &ebusctl("read -f $regulator_busname BankHolidayStartPeriod");

# убирем возврат строки
$daysathome_start_date =~s /\x{0a}//g;

# получаем день месяц год конца режима "планирование дней дома" 
my ($daysathome_start_day,$daysathome_start_month,$daysathome_start_year) = split(/\./, $daysathome_start_date );

# проверяем правильность даты
if (check_date($daysathome_start_year,$daysathome_start_month,$daysathome_start_day) != 1)
  {
	return "","";
  }

# проверяем разницу дней конца и начала режима (если она равна 0 то режим не работает)
if (Delta_Days($daysathome_start_year,$daysathome_start_month,$daysathome_start_day,$daysathome_end_year,$daysathome_end_month,$daysathome_end_day) > 0)
  {
	# проверяем, попадает ли текущая дата регулятора в диапазон дат режима
	if ((Delta_Days($daysathome_start_year,$daysathome_start_month,$daysathome_start_day,$reg_year,$reg_month,$reg_day) >= 0) and (Delta_Days($reg_year,$reg_month,$reg_day,$daysathome_end_year,$daysathome_end_month,$daysathome_end_day) >= 0))
	  {
		# мы в интервали - временная программа активна
		return "daysathome",$daysathome_end_day.".".$daysathome_end_month.".".$daysathome_end_year;
	  }
  }

# а теперь тоже самое для программы "отпуск" (планирование дней не дома)

# дата конца режима
my $daysaway_end_date = &ebusctl("read -f $regulator_busname HolidayEndPeriod");

# убирем возврат строки
$daysaway_end_date =~s /\x{0a}//g;

# получаем день месяц год конца режима "планирование дней дома" 
my ($daysaway_end_day,$daysaway_end_month,$daysaway_end_year) = split(/\./, $daysaway_end_date );

# проверяем правильность даты
if (check_date($daysaway_end_year,$daysaway_end_month,$daysaway_end_day) != 1)
  {
	return "","";
  }

# дата начала режима
my $daysaway_start_date = &ebusctl("read -f $regulator_busname HolidayStartPeriod");

# убирем возврат строки
$daysaway_start_date =~s /\x{0a}//g;

# получаем день месяц год конца режима "планирование дней дома" 
my ($daysaway_start_day,$daysaway_start_month,$daysaway_start_year) = split(/\./, $daysaway_start_date );

# проверяем правильность даты
if (check_date($daysaway_start_year,$daysaway_start_month,$daysaway_start_day) != 1)
  {
	return "","";
  }

# проверяем разницу дней конца и начала режима (если она равна 0 то режим не работает)
if (Delta_Days($daysaway_start_year,$daysaway_start_month,$daysaway_start_day,$daysaway_end_year,$daysaway_end_month,$daysaway_end_day) > 0)
  {
	# проверяем, попадает ли текущая дата регулятора в диапазон дат режима
	if ((Delta_Days($daysaway_start_year,$daysaway_start_month,$daysaway_start_day,$reg_year,$reg_month,$reg_day) >= 0) and (Delta_Days($reg_year,$reg_month,$reg_day,$daysaway_end_year,$daysaway_end_month,$daysaway_end_day) >= 0))
	  {
		# мы в интервали - временная программа активна
		return "daysaway",$daysaway_end_day.".".$daysaway_end_month.".".$daysaway_end_year;
	  }
  }

# если дошли до конца значит ни один режим не активирован и ошибок нет
return "none","";

}

#-----------------------------------------------------------------------------------

# функция читает и возвращает номер специального режима зоны
# получает либо номер зоны, либо hwc для горячей воды, либо пусто (тогда возвращает общее значение SFmode в регуляторе)
# в случае ошибки возвращает ""

sub get_zone_sfmode_number {

# чтение входных параметров
my $this_zone_type = @_[0];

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
	return ("");
  }

# читаем режим
my $zone_mode = &ebusctl("read -f $regulator_busname -n ".$regulator_zone_name."SFMode");

# если ошибка то пусто
$zone_mode = &return_empty_on_error($zone_mode);

# убираем возврат строки
$zone_mode =~s /\x{0a}//g;

return $zone_mode;

}

# --------------------------------------------------------------------------------

# функция читает текущий статус ошибки регулятора или теплогенератора и возвращает код ошибки или сообщение
# получает тип устройства "heater" "regulator"
# если отсутствует подключение к ebusd то взвращает пусто, если ошибка подключения по шине то возвращает "nosignal" 
# если ошибок нет то возвращает "ok"
# если ошибка при выполнении то возвращает "error"
# если получен код ошибки то возвращет его

sub read_equipment_error_status {

# чтение входных параметров
my $equipment_type = @_[0];

my $circuit_name = "";

if ($equipment_type eq "heater")
  {
	$circuit_name = $heater_busname;
  }
elsif ($equipment_type eq "regulator")
  {
	$circuit_name = $regulator_busname;
  }
else
  {
	return "error";
  }

if ($circuit_name ne "")
  {
	# читаем текущий статус ошибки 
	my $err_status = &ebusctl("read -f $circuit_name currenterror");
 
	if ($err_status eq "")
	  {
		return "";
	  }
	
	if ($err_status eq "ERR: no signal\x{0a}")
	  {
		return "nosignal";
	  }

	if ($err_status eq "-;-;-;-;-\x{0a}")
	  {
		return "ok";
	  }
	  
	# если ошибка но не по потере связи (тогда вылетели бы раньше)
	if (&return_empty_on_error($err_status) eq "")
	  {
		return "error";
	  }
	
	# убирем возврат строки
	$err_status =~s /\x{0a}//g;

	# если ни одно из условий не сработало - то значит ошибка - первый элемент в строке 
	my $err_number = (split(/;/, $err_status))[0];

	return $err_number;
  }
else
  {
	return "error";
  }
}

# --------------------------------------------------------------------------------

# функция читает даты начала и конца глообальных режим регулятора (отсутствие = планирование дней не дома, присутствие = планирование дней я дома)
# получает название режима (daysathome|daysaway)
# возвращает дату начала и второй переменной возвращает дату окончания режима. 
# при ошибке возвращает "",""

sub get_mode_start_end_dates {

# чтение входных параметров
my $mode_name = @_[0];

my $regulator_param_name = "";

# разные имена параметров в зависимости от режима
if ($mode_name eq "daysaway")
  {
	$regulator_param_name = "Holiday";
  }
elsif ($mode_name eq "daysathome")
  {
	$regulator_param_name = "BankHoliday";
  }
else 
  {
	return "","";
  }

# получаем имя регулятора
my $circuit_name = &read_regulator_option("circuitname");

# читаем дату начала режима 
my $mode_start_date = &return_empty_on_error(&ebusctl("read -f $regulator_busname ".$regulator_param_name."StartPeriod"));

if ($mode_start_date eq "")
  {
	return "","";
  }

# читаем дату окончания режима 
my $mode_end_date = &return_empty_on_error(&ebusctl("read -f $regulator_busname ".$regulator_param_name."EndPeriod"));

if ($mode_end_date eq "")
  {
	return "","";
  }


# убирем возврат строки
$mode_start_date =~s /\x{0a}//g;
$mode_end_date =~s /\x{0a}//g;

return $mode_start_date, $mode_end_date;

}

#-----------------------------------------------------------------------------------

# функция получает даты начала и окончания режима и текущую дату регулятора
# возвращает "yes" если режим запланирован и "no" если не запланирован.
# при ошибке возвращает ""

sub check_mode_scheduled {

# чтение входных параметров
my $mode_start_date = @_[0];
my $mode_end_date   = @_[1];
my $regulator_date  = @_[2];

# получаем день месяц год начала режима
my ($mode_start_day,$mode_start_month,$mode_start_year) = split(/\./, $mode_start_date);

# получаем день месяц год конца режима
my ($mode_end_day,$mode_end_month,$mode_end_year) = split(/\./, $mode_end_date);

# получаем день месяц год регулятора
my ($reg_day,$reg_month,$reg_year) = split(/\./, $regulator_date );

# проверяем правильность дат
if (check_date($reg_year,$reg_month,$reg_day) != 1 or check_date($mode_start_year,$mode_start_month,$mode_start_day) != 1 or check_date($mode_end_year,$mode_end_month,$mode_end_day) != 1)
  {
	return "";
  }

# проверяем разницу дней конца и начала режима (если она равна 0 то режим не работает)
if (Delta_Days($mode_start_year,$mode_start_month,$mode_start_day,$mode_end_year,$mode_end_month,$mode_end_day) > 0 and Delta_Days($reg_year,$reg_month,$reg_day,$mode_start_year,$mode_start_month,$mode_start_day) > 0)
  {
	return "yes";
  }

# если дошли до конца значит режим не запланирован и ошибок нет
return "no";

}

#-----------------------------------------------------------------------------------

# функция получает дату в формате "дд.мм.гг"
# проверяет формат и возвращает 4 переменные: сообщение об ошибке(пусто если все норм), дд.мм.гг (будут пустые если ошибка)

sub check_date_format {

my $date_to_check = @_[0];

# убираем пробелы
$date_to_check  =~ s/ +//g;

# проверяем формат даты
if ($date_to_check !~/^[0-9]{1,2}\.[0-9]{1,2}\.[0-9]{4}$/)
  {
	return "неверный формат даты","","","";
  }

# получаем дмг
my ($day,$month,$year) = split(/\./, $date_to_check);
	
if (check_date($year,$month,$day) != 1)
  {
	return "неверная дата","","","";
  }

return "",$day,$month,$year;

}

#-----------------------------------------------------------------------------------

# функция получает название режима, новые начальную и конечную даты режима, а также текущую дату регулятора
# возвращает 3 переменные: собщение об ошибке (пусто если все норм) дату начала и дату конца режима (пусты если ошибка)

sub check_new_mode_dates_are_suitable {

my $mode_name 		= @_[0];
my $mode_start_date = @_[1];
my $mode_end_date   = @_[2];
my $regulator_date  = @_[3];


# проверяем формат начальной даты
my ($err_msg,$start_day,$start_month,$start_year) = &check_date_format($mode_start_date);

if ($err_msg ne "")
  {
	return $err_msg." начала режима","","";
  }

# проверяем формат конечной даты
my ($err_msg,$end_day,$end_month,$end_year) = &check_date_format($mode_end_date);

if ($err_msg ne "")
  {
	return $err_msg." конца режима","","";
  }
  
# проверяем чтобы дата конца была позже начала
if (Delta_Days($start_year,$start_month,$start_day,$end_year,$end_month,$end_day) <= 0 )
  {
	return  "дата завершения должна быть позже даты начала","","";
  }
  
# получаем день месяц год регулятора
my ($reg_day,$reg_month,$reg_year) = split(/\./, $regulator_date );

# проверям правильность даты регулятора
if (check_date($reg_year,$reg_month,$reg_day) != 1)
  {
	return "неверная дата регулятора","","";
  }
	
# далее проверяем чтобы дата начала режима была равна или позже даты регулятора 
if (Delta_Days($reg_year,$reg_month,$reg_day,$start_year,$start_month,$start_day) < 0 )
 {
	return "дата начала не должна быть раньше текущей даты","","";
 }

# инициализируем переменные
my $other_mode_start = "";
my $other_mode_end = "";

# получаем даты другого временного режима
if ($mode_name eq "daysaway")
  {
	($other_mode_start,$other_mode_end) = &get_mode_start_end_dates("daysathome");
  }
elsif ($mode_name eq "daysathome")
  {
	($other_mode_start,$other_mode_end) = &get_mode_start_end_dates("daysaway");
  }		
		
# преобразуем полученные даты
my ($other_mode_start_day,$other_mode_start_month,$other_mode_start_year) = split(/\./, $other_mode_start );
my ($other_mode_end_day,$other_mode_end_month,$other_mode_end_year) = split(/\./, $other_mode_end );

if (check_date($other_mode_end_year,$other_mode_end_month,$other_mode_end_day) != 1 or check_date($other_mode_start_year,$other_mode_start_month,$other_mode_start_day) != 1)
  {
	return "ошибка получения дат режима","","";
  }			

# если продолжительнось другого режима не 0 то можем пересечься
if (Delta_Days($other_mode_start_year,$other_mode_start_month,$other_mode_start_day,$other_mode_end_year,$other_mode_end_month,$other_mode_end_day) > 0) 
  {
	# если дата начала нашего режима внутри другого режима и продолжительность другого режима не 0 то ошибка
	if (Delta_Days($other_mode_start_year,$other_mode_start_month,$other_mode_start_day,$start_year,$start_month,$start_day) >=0 and Delta_Days($start_year,$start_month,$start_day, $other_mode_end_year,$other_mode_end_month,$other_mode_end_day) >= 0)
      {
		return "дата начала пересекается с другим режимом","","";
      }

	# если дата конца нашего режима внутри другого режима и продолжительность другого режима не 0 то ошибка
	if (Delta_Days($other_mode_start_year,$other_mode_start_month,$other_mode_start_day,$end_year,$end_month,$end_day) >=0 and Delta_Days($end_year,$end_month,$end_day, $other_mode_end_year,$other_mode_end_month,$other_mode_end_day) >= 0)
      {
		return "дата окончания пересекается с другим режимом","","";
      }
 
	# если мы включаем внутрь другой режим то ошибка 
	# если дата начала нашего режима раньше начала другого режима, а дата конца позже конца другого режима то ошибка
	if (Delta_Days($start_year,$start_month,$start_day,$other_mode_start_year,$other_mode_start_month,$other_mode_start_day) > 0 and Delta_Days($other_mode_end_year,$other_mode_end_month,$other_mode_end_day, $end_year,$end_month,$end_day) > 0)
      {
		return "заданные даты включают в себя другой режим","","";
      }
  }
  
# если мы тут то не пересекаемся или пересекаемся но второй режим нулевой длины
return "",$start_day.".".$start_month.".".$start_year,$end_day.".".$end_month.".".$end_year;

}

# --------------------------------------------------------------------------------

# функция ВЫКЛЮЧАЕТ глобальные режимы регулятора
# получает название режима (off|daysathome|daysaway)
# ничего не возвращает - даже при ошибке 

sub disable_global_mode {

# чтение входных параметров
my $mode_name = @_[0];

if ($mode_name !~ /^(off|daysaway|daysathome)$/)
  {
	return;
  }

# начинаем с режима "система ВЫКЛ"
if ($mode_name eq "off")
  {
	&ebusctl("write $regulator_busname GlobalSystemOff 0");
	return;
  }

my $regulator_param_name = "";

# разные имена параметров в зависимости от режима
if ($mode_name eq "daysaway")
  {
	$regulator_param_name = "Holiday";
  }
elsif ($mode_name eq "daysathome")
  {
	$regulator_param_name = "BankHoliday";
  }

# получаем начальную и конечные даты режима
my ($mode_start, $mode_end) = &get_mode_start_end_dates($mode_name);

# разбиваем даты на дмг
my ($mode_start_day,$mode_start_month,$mode_start_year) = split(/\./,$mode_start);
my ($mode_end_day,$mode_end_month,$mode_end_year) = split(/\./, $mode_end );

# проверяем даты на правильность
if (check_date($mode_start_year,$mode_start_month,$mode_start_day) != 1 or check_date($mode_end_year,$mode_end_month,$mode_end_day) != 1)
  {
	return;
  }

# проверяем длительность режима (если больше нуля то пишем начальную дату=конечной для выкл режима)
if (Delta_Days($mode_start_year,$mode_start_month,$mode_start_day,$mode_end_year,$mode_end_month,$mode_end_day) > 0 )
  {
	&ebusctl("write $regulator_busname ".$regulator_param_name."StartPeriod ".$mode_end);
  }

return;

}

# --------------------------------------------------------------------------------

# функция пытается активировать режим "система выкл". возвращает текст диагностики.
# в случае успеха возвращает две текстовых переменных (сообщение для пользователя, уведомление для остальных пользователей)
# никаких параметров не получает

sub run_bot_cmd_off{

# инициализируем сообщение об ошибке
my $return_text = 'Произошла внутренняя ошибка при активации режима "система ВЫКЛ".';

# читаем время и дату регулятора
my $reg_date = &ebusctl("read -f $regulator_busname Date");
$reg_date = &return_empty_on_error($reg_date); 
$reg_date =~ s/\x{0a}//g;

# если ошибка
if ($reg_date eq "")
  {
	return $return_text;
  }

# проверяем не включен ли один из глобальных режимов регулятора
my ($global_mode,$mode_end_date) = &check_regulator_global_mode($reg_date); 

if ($global_mode eq "off")
  {
	return 'Выполнение команды не требуется: режим <b>"система ВЫКЛ"</b> уже активен.';
  }

if ($global_mode eq "daysathome")
  {
	return 'Выполнение команды невозможно т.к. активен (по '.$mode_end_date.' включительно) режим <b>"Планирование дней я дома"</b>.';
  }

if ($global_mode eq "daysaway")
  {
	return 'Выполнение команды невозможно т.к. активен (по '.$mode_end_date.' включительно) режим <b>"Планирование дней не дома (отсутствие)"</b>.';
  }

# ошибка при чтении режима регулятора
if ($global_mode eq "")
  {
	return $return_text;
  }

# нет активных глобальных режимов - проверяем запланированы ли глобальные режимы

# читаем начало и конец режима "отсутствие"
my ($daysaway_mode_start_date, $daysaway_mode_end_date) = &get_mode_start_end_dates("daysaway");
my $daysaway_scheduled_result = &check_mode_scheduled($daysaway_mode_start_date, $daysaway_mode_end_date, $reg_date);
					
# проверяем запланирован ли режим 	
if ($daysaway_scheduled_result eq "yes")
  {
	return 'Выполнение команды невозможно т.к. с '.$daysaway_mode_start_date.' по '.$daysaway_mode_end_date.' включительно запланирован режим <b>"Планирование дней не дома (отсутствие)"</b>.';
  }
elsif ($daysaway_scheduled_result eq "")
  {
	return $return_text;
  }

# читаем начало и конец режима "я дома"
my ($daysathome_mode_start_date, $daysathome_mode_end_date) = &get_mode_start_end_dates("daysathome");
my $daysathome_scheduled_result = &check_mode_scheduled($daysathome_mode_start_date, $daysathome_mode_end_date, $reg_date);

# проверяем запланирован ли режим 	
if ($daysathome_scheduled_result eq "yes")
  {
	return 'Выполнение команды невозможно т.к. с '.$daysathome_mode_start_date.' по '.$daysathome_mode_end_date.' включительно запланирован режим <b>"Планирование дней я дома"</b>.';
  }
elsif ($daysathome_scheduled_result eq "")
  {
	return $return_text;
  }

# теперь можно выключать систему
&ebusctl("write $regulator_busname GlobalSystemOff 1");

# после задержки перечитываем режим
sleep (1);
($global_mode,$mode_end_date) = &check_regulator_global_mode($reg_date); 

if ($global_mode eq "off")
  {
	return ('Успешно активирован режим'."\n".'<b>"система ВЫКЛ".</b>', 'активирован режим <b>"система ВЫКЛ".</b>');
  }

return $return_text;
	
}

# --------------------------------------------------------------------------------

# функция пытается активировать режим "планирование дней не дома (отстутствие)". возвращает текст диагностики.
# получает полный текст команды

sub run_bot_cmd_daysaway{

# подключаем модуль проверки дат
use Date::Pcalc qw( check_date Delta_Days );

# получаем полный текст команды
my $bot_cmd_text = @_[0];

# инициализируем сообщение об ошибке
my $return_text = 'Произошла внутренняя ошибка при активации режима "планирование дней не дома (отсутствие)".';

# читаем время и дату регулятора
my $reg_date = &ebusctl("read -f $regulator_busname Date");
$reg_date = &return_empty_on_error($reg_date); 
$reg_date =~ s/\x{0a}//g;

# если ошибка
if ($reg_date eq "")
  {
	return $return_text;
  }

# убираем возврат строки из даты
$reg_date =~s /\x{0a}//g;

# проверяем не включен ли один из глобальных режимов регулятора
my ($global_mode,$mode_end_date) = &check_regulator_global_mode($reg_date); 

if ($global_mode eq "off")
  {
	return 'Выполнение команды невозможно т.к. активен режим <b>"система ВЫКЛ"</b>.';
  }

if ($global_mode eq "daysathome")
  {
	return 'Выполнение команды невозможно т.к. активен (по '.$mode_end_date.' включительно) режим <b>"Планирование дней я дома"</b>.';
  }

if ($global_mode eq "daysaway")
  {
	return 'Выполнение команды невозможно т.к. запрошенный режим <b>"Планирование дней не дома (отсутствие)"</b> уже активен (по '.$mode_end_date.' включительно).';
  }

# ошибка при чтении режима регулятора
if ($global_mode eq "")
  {
	return $return_text;
  }

# активные режимы проверены - теперь проверяем есть ли запланированный режим "отсуствие"

# читаем начало и конец режима "отсутствие"
my ($daysaway_mode_start_date, $daysaway_mode_end_date) = &get_mode_start_end_dates("daysaway");
my $daysaway_scheduled_result = &check_mode_scheduled($daysaway_mode_start_date, $daysaway_mode_end_date, $reg_date);
	
# проверяем запланирован ли режим 	
if ($daysaway_scheduled_result eq "yes")
  {
	return 'Выполнение команды невозможно т.к. с '.$daysaway_mode_start_date.' по '.$daysaway_mode_end_date.' включительно уже запланирован режим <b>"Планирование дней не дома (отсутствие)"</b>.';
  }
elsif ($daysaway_scheduled_result eq "")
  {
	return $return_text;
  }

# нет активных режимов и нет запланированного режима (который мы хотим включить)
# можно проверять текст команды

# с помощью регулярного выражения получаем нужные параметры
$bot_cmd_text =~ /^отпуск ([0-9]{1,2}\.[0-9]{1,2}\.[0-9]{4})(?:| температура ([0-9]{1,2}(?:|\.5|,5)))$/;

my $mode_end_date = $1;
my $desired_temp = $2;

# проверяем формат конечной даты
my ($err_msg,$end_day,$end_month,$end_year) = &check_date_format($mode_end_date);

if ($err_msg ne "")
  {
	return "Ошибка: ".$err_msg;
  }

# заменяем в значении температуры запятую на точку (если есть)
$desired_temp =~s /\x{0a}//g;
$desired_temp =~ s/,/\./g;

# проверяем значение температуры
if ($desired_temp ne "" and (($desired_temp*1) > 30 or ($desired_temp*1) < 5))
  {
	return "Ошибка: значение температуры вне допустимого диапазона 5..30°C";
  }

# проверяем правильно ли заданы начальная и конечная дата режима
my ($err_msg, $write_start_date, $write_end_date) = &check_new_mode_dates_are_suitable("daysaway", $reg_date, $end_day.".".$end_month.".".$end_year, $reg_date);
	
if ($err_msg ne "") # ошибка в задании интервала дат
  {
	return "Ошибка: ".$err_msg;
  }

# если задана температура то записываем ее в регулятор
if ($desired_temp ne "")
  {
	&ebusctl("write $regulator_busname HolidayTemp ".$desired_temp);
  }
 
# cобственно запись дат режима 
&ebusctl("write $regulator_busname HolidayStartPeriod ".$write_start_date);
&ebusctl("write $regulator_busname HolidayEndPeriod ".$write_end_date);

# задержка после записи
sleep (1);

# перечитываем режим
($global_mode,$mode_end_date) = &check_regulator_global_mode($reg_date); 

# перечитваем температуру режима 
my $daysaway_temp = &return_empty_on_error(&ebusctl("read -f $regulator_busname HolidayTemp")); 
$daysaway_temp =~s /\x{0a}//g;

if ($daysaway_temp eq "")
  {
	$daysaway_temp = "--";
  }

# если режим успешно изменен
if ($global_mode eq "daysaway")
  {
	return ('Успешно активирован режим'."\n".'<b>"Планирование дней не дома (отсутствие)".</b> (по '.$mode_end_date.' включительно). Поддерживаемая температура: '.$daysaway_temp."°C", 'активирован (по '.$mode_end_date.' включительно) режим <b>"Планирование дней не дома (отсутствие)"</b>. Поддерживаемая температура: '.$daysaway_temp."°C");
  }

return $return_text;

}

# --------------------------------------------------------------------------------

# функция пытается выключить активный глобальный режим. возвращает текст диагностики.
# в случае успеха возвращает две текстовых переменных (сообщение для пользователя, уведомление для остальных пользователей)
# никаких параметров не получает

sub run_bot_cmd_offactiveglobalmode{

# инициализируем сообщение об ошибке
my $return_text = 'Произошла внутренняя ошибка при переводе системы в обычный режим работы.';

# читаем время и дату регулятора
my $reg_date = &ebusctl("read -f $regulator_busname Date");
$reg_date = &return_empty_on_error($reg_date); 
$reg_date =~ s/\x{0a}//g;

# если ошибка
if ($reg_date eq "")
  {
	return $return_text;
  }

# проверяем не включен ли один из глобальных режимов регулятора
my ($global_mode,$mode_end_date) = &check_regulator_global_mode($reg_date); 

if ($global_mode eq "")
  {
	return $return_text;
  }

if ($global_mode eq "none")
  {
	return 'Выполнение команды не требуется: система уже работает в обычном режиме.';
  }

# если включен глобальный режим 
if ($global_mode =~ /^(off|daysaway|daysathome)$/)
  { 
	# выключаем глобальный режим
	&disable_global_mode($global_mode);

	# задержка
	sleep (1);
 }

# перечитываем режим
($global_mode,$mode_end_date) = &check_regulator_global_mode($reg_date); 

if ($global_mode eq "none")
  {
	return ('Система успешно переведена в обычный режим работы.','система переведена в обычный режим работы.');
  }

return $return_text;

}

#-----------------------------------------------------------------------------------

# функция возвращает текст статуса системы для отправки через telegram бота
# ничего не получает 

sub generate_system_status_text_for_tlgbot {

my $status_text="<b>Текущее состояние системы:</b>\n\n";

# проверяем включен ли ознакомительный режим
if ($eval_limitation == 1)
  {
	# если присутствует сохраненный лицензионный ключ
	if (glob($webcontrol_dir."lic/*.lic"))
	  {
		$telegram_evaluation_banner = $telegram_evaluation_banner_license_error;
	  }
	
	$status_text=$telegram_evaluation_banner.$status_text;
  }

# читаем ошибки теплогенератора и регулятора
my $equipment_errors = &check_current_system_error_status_for_tlgbot;

if ($equipment_errors ne "")
  {
	$status_text = $status_text.$equipment_errors;
  }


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
		$status_text = $status_text."Сработало напоминание о техобслуживании\n\n";
	  }
	else
	  {
		$status_text = $status_text."Сработало напоминание о техобслуживании $maintenence_date\n\n";
	  }
  }

# читаем время и дату регулятора
my $reg_date = &ebusctl("read -f $regulator_busname Date");
$reg_date = &return_empty_on_error($reg_date); 

# убираем возврат строки
$reg_date =~s /\x{0a}//g;

# читаем время регулятора
my $reg_time = &ebusctl("read -f $regulator_busname Time");
$reg_time = &return_empty_on_error($reg_time); 

# убираем возврат строки
$reg_time =~s /\x{0a}//g;

# инициализируем состояние глобального режима и дату его окончания
my $global_mode = "";
my $mode_end_date = "";

# если нет ошибки чтения времени и даты
if ($reg_date ne "" and $reg_time ne "")
  {
	# проверяем не включен ли один из глобальных режимов регулятора
	($global_mode,$mode_end_date) = &check_regulator_global_mode($reg_date); 

	# инициализируем сообщение глобального режима
	my $global_mode_message = ""; # "Система работает в обычном режиме.";

	# если глобальный режим включен
	if ($global_mode =~ /^(off|daysaway|daysathome)$/)
	  {
		# если есть дата - добавляем
		if ($mode_end_date ne "")
		  {
			$mode_end_date = " по ".$mode_end_date." (включительно)";
		  }
		
		# инициализируем переменную желаемой температуры в режиме отсутствие / отпуск
		my $daysaway_temp = "";

		# если режим отсутсвие то читаем еще и температуру режима
		if ($global_mode eq "daysaway")
		  {
			# читаем поддерживаемую температуру
			$daysaway_temp = &return_empty_on_error(&ebusctl("read -f $regulator_busname HolidayTemp")); 
			
			# убираем возврат строки
			$daysaway_temp  =~s /\x{0a}//g;
		  
			if ($daysaway_temp ne "")
			  {
				$daysaway_temp = ". Поддерживаемая температура: ".$daysaway_temp."°C";
			  }
		  }
		
		# выводим соответствующее сообщение о включенном режиме
		$global_mode_message = 'Включен специальный режим работы системы: <i>"'.$zone_sfmode{$global_mode}.'"</i>'.$mode_end_date.$daysaway_temp."\n\n";
	  }
	 
	# проверяем есть ли запланированные глобальные режимы
	  
	# читаем начало и конец режима "отсутствие" и режима "планирование дней дома"
	my ($daysaway_mode_start_date, $daysaway_mode_end_date) = &get_mode_start_end_dates("daysaway");
	my ($daysathome_mode_start_date, $daysathome_mode_end_date) = &get_mode_start_end_dates("daysathome");

	# проверяем запланирован ли режим "отсуствие"
	if (&check_mode_scheduled($daysaway_mode_start_date, $daysaway_mode_end_date, $reg_date) eq "yes")
	  {
		# читаем поддерживаемую температуру
		my $daysaway_temp = &return_empty_on_error(&ebusctl("read -f $regulator_busname HolidayTemp")); 
		
		# убираем возврат строки
		$daysaway_temp  =~s /\x{0a}//g;
	  
		if ($daysaway_temp ne "")
		  {
			$daysaway_temp = ". Поддерживаемая температура: ".$daysaway_temp."°C";
		  }
		
		# выводим соответствующее сообщение о включенном режиме
		$global_mode_message = 'C '.$daysaway_mode_start_date.' по '.$daysaway_mode_end_date.' (включительно) запланирован специальный режим работы системы: <i>"'.$zone_sfmode{"daysaway"}.'"</i>'.$daysaway_temp."\n\n";
	  }

	# проверяем запланированны ли режим "я дома"
	if (&check_mode_scheduled($daysathome_mode_start_date, $daysathome_mode_end_date, $reg_date) eq "yes")
	  {
		# выводим соответствующее сообщение о включенном режиме
		$global_mode_message = $global_mode_message.'C '.$daysathome_mode_start_date.' по '.$daysathome_mode_end_date.' (включительно) запланирован специальный режим работы системы: <i>"'.$zone_sfmode{"daysathome"}.'"</i>'."\n\n";
	  }
	  
	# выводим текущий режим работы системы
	$status_text = $status_text.$global_mode_message;
	
	# выводим дату и время регулятора
	$status_text = $status_text."Время и дата регулятора: ".$reg_time." ".$reg_date."\n";
  }

# читаем температуру на улице из регулятора (т.к. может быть настроен сдвиг)
my $outside_temp = &ebusctl("read -f $regulator_busname DisplayedOutsideTemp");

# если ошибка то пусто
$outside_temp = &return_empty_on_error($outside_temp);

# при ошибке выводим прочерки
if ($outside_temp eq "")
  {
	$outside_temp = "--";
  }
else
  {
	$outside_temp = &format_temperature($outside_temp);
  }

$status_text = $status_text."Уличный датчик: ".$outside_temp."°C\n\n";

# выводим температуру и влажность непосредственно из VRC700
if (&read_regulator_option("show_700_temp_humidity") eq "yes")
  {
	# заголовок 
	$status_text = $status_text."<b>Регулятор VRC700</b>\n";

	# читаем температуру VRC700
	my $regulator_temp = &ebusctl("read -f $regulator_busname RoomTemp");

	# если ошибка то пусто
	$regulator_temp = &return_empty_on_error($regulator_temp);

	# при ошибке выводим прочерки
	if ($regulator_temp eq "")
	  {
		$regulator_temp = "--";
	  }
	else
	  {		
		$regulator_temp = &format_temperature($regulator_temp)."°C";
	  }
  
	# добавляем температуру в показания
	$status_text = $status_text."Температура: ".$regulator_temp."\n";

	# читаем относительную влажность воздуха самого VRC700
	my $regulator_humidity = &get_room_humidity_for_zone_mapping(1);  

	# если нет ошибки то выводим показания
	if ($regulator_humidity ne "")
	  {
		# убираем возврат строки
		$regulator_humidity =~s /\x{0a}//g;
		
		$status_text = $status_text."Относительная влажность воздуха: ".$regulator_humidity."%\n";
	  }

	# вставляем пустую стороку
	$status_text = $status_text."\n";

  }

# выводим температуры и режимы по включенным отопительным зонам

# счетчик отопительных зон
my $this_zone_number = 1;

# в цикле формируем html статуса по доступным отопительным зонам 
while ($this_zone_number <= 9)
  {
	# если зона доступна то генерируем html с ее статусом 
	if (&read_regulator_option("z".$this_zone_number."_present") eq "yes" and (((&get_min_zone_number_selected_by_user) == $this_zone_number and $eval_limitation == 1) or $eval_limitation == 0))
	  {
		# читаем имя зоны
		my $zone_name = &get_zone_name($this_zone_number);

		# если имя не пусто то добавляем к нему скобки
		if ($zone_name ne "")
		  {
			$zone_name = " (".$zone_name.")";
		  }

		# заголовок зоны
		$status_text = $status_text."<b>Отопительная зона ".$this_zone_number.$zone_name."</b>\n";

		# читаем желаемую температуру зоны (может быть у непривязанной зоны)
		my $desired_zone_temp = &get_desired_zone_temp($this_zone_number);

		# читаем привязку зоны
		my $this_zone_mapping = &get_zone_mapping($this_zone_number);

		# сообщение о привязке зоны
		my $zone_mapping_txt = "";
		
		# проверяем привязана ли зона
		if ($this_zone_mapping =~ /^[0-9]{1}$/ and ($this_zone_mapping*1) > 0)
		  {
			# выводим какое устройство привязано к зоне
			if ($this_zone_mapping == 1)
			  {
				$zone_mapping_txt = "Привязка зоны: VRC700\n";
			  }
			elsif(($this_zone_mapping*1) > 1)
			  {
				$zone_mapping_txt = "Привязка зоны: VR91 адр.".(($this_zone_mapping*1)-1)."\n";
			  }
			
			# читаем температуру отопительной зоны
			my $zone_temp = &ebusctl("read -f $regulator_busname z".$this_zone_number."RoomTemp");

			# если ошибка то пусто
			$zone_temp = &return_empty_on_error($zone_temp);

			# при ошибке выводим прочерки
			if ($zone_temp eq "")
			  {
				$zone_temp = "--";
			  }
			else
			  {		
				$zone_temp = &format_temperature($zone_temp)."°C";
			  }
		  
			# добавляем температуру в показания
			$status_text = $status_text."Температура: ".$zone_temp." (желаемая: ".$desired_zone_temp."°C)\n";

			# читаем относительную влажность воздуха
			my $zone_humidity = &get_room_humidity_for_zone_mapping($this_zone_mapping);  

			# если нет ошибки то выводим показания
			if ($zone_humidity ne "")
			  {
				# убираем возврат строки
				$zone_humidity =~s /\x{0a}//g;
				
				$status_text = $status_text."Относительная влажность воздуха: ".$zone_humidity."%\n";
			  }
		  }	
		elsif ($desired_zone_temp ne "--") # нет привязки зоны и желаемая температура не "--" т.е. ошибка
		  {
			# добавляем желаемую температуру
			$status_text = $status_text."Желаемая температура: ".$desired_zone_temp."°C\n";
		  }		


		# читаем режимы только если не включен глобальный режим
		if ($global_mode eq "none")
		  {
			# читаем спецрежим отопительной зоны и если не включен то читаем обычный режим зоны
			my $this_zone_sfmode = &get_zone_sfmode_number($this_zone_number);

			if ($this_zone_sfmode =~ /^(1|2|3|4|5|6)$/) # спец. режим включен
			  {
				$status_text = $status_text."Включен специальный режим: <i>".$zone_sfmode{$this_zone_sfmode}."</i>\n";
			  }
			elsif ($this_zone_sfmode eq "0") # спец. режим выключен
			  {
				# получаем текущий обычный режим работы зоны
				my $this_zone_mode = &get_zone_mode_number($this_zone_number);
				
				# инициализируем состояние режима авто
				my $auto_mode_submode = "";
				
				# инициализируем период действия текущего режима
				my $mode_end_time = "";
				
				# если режим авто то надо по временному окну определить какое изображение выводить - день или ночь
				if ($this_zone_mode == 1)
				  {
					# проверяем внутри ли мы временного окна
					my ($inside_window, $period_end) = &are_we_inside_timewindow($this_zone_number, $reg_date, $reg_time);
					
					# если есть время окончания текущего периода-выводим
					if ($period_end ne "")
					  {
						$mode_end_time = " до $period_end";
					  }
					
					if ($inside_window == 1) #день
					  {
						$auto_mode_submode = " (День)";
					  }
					else #ночь
					  {
						$auto_mode_submode = " (Ночь)";	
					  }
				  }
				# выводим режим отопительной зоны
				$status_text = $status_text."Текущий режим: <i>".$zone_operation_mode{$this_zone_mode}.$auto_mode_submode."</i>".$mode_end_time."\n";
			  }
		  }
		
		# добавляем привязку зоны
		$status_text = $status_text.$zone_mapping_txt;
		
		# вставляем пустую стороку
		$status_text = $status_text."\n";
	  }
	# увеличиваем счетчик
	$this_zone_number += 1;
  }

# если есть приготовление горячей воды то добавляем его статус
if (&read_regulator_option("hotwater_present") eq "yes")
  {
	# выводим заголовок зоны
	$status_text = $status_text."<b>Приготовление горячей воды</b>\n";
	
	# показываем режим зоны ГВС только если глобальный режим выключен
	if ($global_mode eq "none") # глобальные режимы не активны
	  {
		# сначала читаем специальный режим зоны и не равен ли он 0 (авто=выкл спец. режим)
		my $zone_sfmode_number = &get_zone_sfmode_number("hwc");

		# проверяем включен ли спец. режим
		if ($zone_sfmode_number =~ /^(1|2|3|4|5|6)$/)
		  {
			# сообщение о включении специального режима
			$status_text = $status_text."Включен специальный режим: <i>".$zone_sfmode{$zone_sfmode_number}."</i>\n";
		  }
		elsif ($zone_sfmode_number eq "0") # спец режим выключен
		  {
			# читаем текущий режим зоны 
			my $zone_mode_number = &get_zone_mode_number("hwc");
			
			# если номер не пуст то выводим название режима и картинку
			if ($zone_mode_number ne "")
			  {
				# инициализируем переменные для показа
				my $onoff = "";
				my $mode_end_time = "";	

				# если режим авто то надо определить подрежим
				if ($zone_mode_number == 1)
				  {
					# проверяем внутри ли мы временного окна
					my ($inside_window, $period_end) = &are_we_inside_timewindow("hwc", $reg_date, $reg_time);
					
					# проверяем внутри ли мы временного окна
					if ($inside_window == 1)
					  {
						$onoff = " (вкл)";
					  }
					else
					  {
						$onoff = " (выкл)";
					  }

					# если есть время окончания текущего периода-выводим
					if ($period_end ne "")
					  {
						$mode_end_time = " до $period_end";
					  }

				  }
				
				# выводим режим приготовления ГВ
				$status_text = $status_text."Текущий режим: <i>".$hwc_operation_mode{$zone_mode_number}.$onoff."</i>".$mode_end_time."\n";
			  }
		  }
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
		$read_hwc_temp = &format_temperature($read_hwc_temp);
	  }
	else
	  {
		$read_hwc_temp = "--";
      }

	# читаем желаемую температуру ГВС (сли ошибка то пусто)
	my $read_hwc_desired_temp = &return_empty_on_error(&ebusctl("read -f $regulator_busname HwcTempDesired"));

	if ($read_hwc_desired_temp ne "")
	  {
		# убираем возврат строки
		$read_hwc_desired_temp =~s /\x{0a}//g;
		
		# присваиваем текущую темературу
		$read_hwc_desired_temp = &format_temperature($read_hwc_desired_temp);
	  }
	else
	  {
		$read_hwc_desired_temp = "--";
	  }
	
	# выводим температуры ГВС
	$status_text = $status_text."Бойлер: ".$read_hwc_temp."°C (настроенная: ".$read_hwc_desired_temp."°C)\n";
	
	# если есть циркуляция то добавляем статус циркуляционного насоса
	if (&read_regulator_option("circulation_present") eq "yes")
	  {		
		my $circulation_status = "";
		
		# читаем статус циркуляционного насоса
		my $circ_status = &ebusctl("read -f $regulator_busname -n HwcCircPumpStatus");

		# если ошибка то пусто
		$circ_status = &return_empty_on_error($circ_status);

		# убираем возврат строки
		$circ_status =~s /\x{0a}//g;

		if ($circ_status eq "1")
		  {
			$circulation_status = "включена";
		  }
		elsif ($circ_status eq "0")
		  {
			$circulation_status = "выключена";
		  }
		else
		  {
			$circulation_status = "---";
		  }

		$status_text = $status_text."Циркуляция ГВС: ".$circulation_status."\n";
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
	if ($legionella_day =~ /^(0|1|2|3|4|5|6|7|8)$/ and $legionella_time ne "") 
	  {
		# заголовок функции защиты от легионелл
		$status_text = $status_text."Ф-ция защиты от легионелл: ";
		
		# формируем текст состояния функции 
		if ($legionella_day eq "0")
		  {
			$status_text = $status_text."выключена\n";
		  }
		elsif ($legionella_day =~ /^(1|2|3|4|5|6|7)$/)
		  {
			$status_text = $status_text."выполняется еженедельно в <b>".$rusweekdaysshort{$legionella_day}."</b> в <b>".$legionella_time."</b>\n";
		  }
		elsif ($legionella_day eq "8")
		  {
			$status_text = $status_text."выполняется <b>ежедневно</b> в <b>".$legionella_time."</b>\n";
		  }
	  }

	# если замкнут управл. контакт ВЫКЛ ГВС (и назначенное действие включено) то выводим соответствующее сообщение
	if (&read_control_contact_state_by_prcfnid("1") eq "0")
	  {
		$status_text = $status_text."\n<i>Замкнут контакт блокировки ГВС</i>\n"; 
	  }
	
	# вставляем пустую стороку
	$status_text = $status_text."\n";
  }

return $status_text;

}

# --------------------------------------------------------------------------------

# функция возвращает значение указывающее к какому регулятору (прибору управления) привязана зона
# если зона не привязана, то чтение комнатной температуры невозможно
# 0=none; 1=VRC700 2=VR91.1 3=VR91.2 4=VR91.3
# получает номер зоны, в случае ошибки возвращает ""

sub get_zone_mapping {

# чтение входных параметров
my $this_zone_type = @_[0];

my $regulator_zone_name = "";

# в зависимости от типа зоны читаем разные переменные регулятора
if ($this_zone_type =~/^[0-9]{1}$/)
  {
	$regulator_zone_name = "z".$this_zone_type;
  }
else
  {
	return ("");
  }

# читаем режим
my $zone_mapping = &ebusctl("read -f $regulator_busname -n ".$regulator_zone_name."RoomZoneMapping");

# если ошибка то пусто
$zone_mapping = &return_empty_on_error($zone_mapping);

# убираем возврат строки
$zone_mapping =~s /\x{0a}//g;

return $zone_mapping;

}

# --------------------------------------------------------------------------------

# функция читает и возвращает номер режима зоны
# получает либо номер зоны, либо hwc для горячей воды,в случае ошибки возвращает ""

sub get_zone_mode_number {

# чтение входных параметров
my $this_zone_type = @_[0];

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
else
  {
	return ("");
  }

# читаем режим
my $zone_mode = &ebusctl("read -f $regulator_busname -n ".$regulator_zone_name."OpMode");

# если ошибка то пусто
$zone_mode = &return_empty_on_error($zone_mode);

# убираем возврат строки
$zone_mode =~s /\x{0a}//g;

return $zone_mode;

}

# --------------------------------------------------------------------------------

# функция проверяет находится ли зона внутри активного временного окна
# получает номер зоны или hwc (для горячей воды), текущую дату и время
# возвращает 1 если зона внутри окна и 0 если нет или ошибка
# вторым параметром возвращает время окончания текущего режима (если мы в окне=конец временного окна) если вне окна=начало следующего временного окна или 24:00 если нет.

sub are_we_inside_timewindow {

# подключаем модуль проверки дат
use Date::Pcalc qw( check_date Day_of_Week );

# чтение входных параметров
my $this_zone_type = @_[0];
my $this_date = @_[1];
my $this_time = @_[2];

# превращает текущую дату в день недели
my ($day,$month,$year) = split(/\./, $this_date);

# инициализируем день недели
my $dow;

# проверяем правильность даты
if (check_date($year,$month,$day) == 1)
  {
	# получаем день ненели
	$dow = Day_of_Week($year,$month,$day);
  }
else
  {
	return 0,"";
  }

# читаем временные окна для текущей зоны и дня недели  
my @time_windows_data =  split(/;/,&get_time_windows($this_zone_type, $dow));

# если ошибка
if ($time_windows_data[0] eq "" and $time_windows_data[1] eq "") # если ошибка при чтении временного окна
  {
	return 0,"";
  }

# получены корректные данные

# переводим текущее время регулятора в секунды
my ($hr,$min,$sec) = split(/:/, $this_time);
my $current_sec = ($hr*3600)+($min*60)+($sec*1);


# счетчик позиции
my $timeslot_pos = 0;

# инициализируем хэш где ключи - значения начала каждого временного окна в секундах, а данные - время чч:мин
my %window_start_time_in_sec;


# цикл по парам значений временного окна
while ($timeslot_pos <= 4)
  {
	# если есть валидный интервал 00-24 мы тогда игнорируем все другие временные окна (в представлении регулятора значение -:- эквивалентно 24:00 - заменяется в функции чтения временных окон)
	if ($time_windows_data[$timeslot_pos] eq "00:00" and $time_windows_data[($timeslot_pos+1)] eq "24:00")
	  {
		# если окно - весь день то всегда попадаем
		return 1,"24:00";
	  }
	elsif ($time_windows_data[$timeslot_pos] ne $time_windows_data[($timeslot_pos+1)]) # если начало и конец временного окна разные 
	  {
		# начало окна в секундах
		my $window_start_sec = &hr_min_to_seconds($time_windows_data[$timeslot_pos]); 

		# добавляем время начала окна в массив
		$window_start_time_in_sec{$window_start_sec} = $time_windows_data[$timeslot_pos];

		# конец окна в секундах
		my $window_end_sec = &hr_min_to_seconds($time_windows_data[($timeslot_pos+1)]);

		# проверяем внутри ли мы окна
		if ($current_sec >= $window_start_sec and $current_sec <= $window_end_sec)
		  {
			# мы внутри
			return 1,$time_windows_data[($timeslot_pos+1)];
		  }
	  }	 
	
	# увеличиваем счетчик слотов
	$timeslot_pos += 2;
  }

# если дошли до этого места то мы не в активных окнах
# надо определить начало следующего активного окна (если оно вообще есть)
# в цикле сравниваем текущее время в секундах с отсортированным по возрастанию времененм начала каждого окна (по ***именам*** ключей хэша %window_start_time_in_sec) 
# т.к. имя ключа - время начала окна в секундах
foreach my $key ( sort { $a <=> $b } keys %window_start_time_in_sec)
  {
	# первый найденный кандидат и есть время начала следующего окна (конец межоконья) 
	if ($current_sec <  ($key*1))
	  {
		return 0,$window_start_time_in_sec{$key};
	  }
  }

# нет активных окон (неактивная зона до конца дня
return 0,"24:00";

}

# --------------------------------------------------------------------------------

# функция преобразует время в формате чч:мм в секунды
# получает валидное значение времени.

sub hr_min_to_seconds {

# чтение входных параметров
my $this_time = @_[0];

my ($hour,$min) = split(/:/,$this_time);

my $sec = ($hour*3600)+($min*60);

return $sec;

}

# --------------------------------------------------------------------------------

# функция читает желаемую температуру зоны
# в случае ошибки возвращает "--"

sub get_desired_zone_temp {

# чтение входных параметров
my $this_zone_number = @_[0];

# читаем температуру из регулятора (т.к. может быть настроен сдвиг)
my $desired_temp = &ebusctl("read -f $regulator_busname z".$this_zone_number."ActualRoomTempDesired");

# если ошибка то пусто
$desired_temp = &return_empty_on_error($desired_temp);

# при ошибке выводим прочерки
if ($desired_temp eq "")
  {
	return "--";
  }
 
 $desired_temp = &format_temperature($desired_temp);
 
return $desired_temp;

}
# --------------------------------------------------------------------------------

# функция выполеяет команды "статус" и "параметры" и возвращает объединенный ответ от этих команд
# ничего не получает 

sub run_bot_cmd_report { 

my $result = &generate_system_status_text_for_tlgbot."\n".&run_bot_cmd_params(1);

return $result;

}

# --------------------------------------------------------------------------------

# функция возвращает текст параметров системы (как на странице веб-интерфейса параметры) для отправки через telegram бота
# ничего не получает 

sub run_bot_cmd_params { 

# чтение входных параметров
my $hide_banner = @_[0];

my $parameters_text="<b>Текущие параметры системы:</b>\n\n";

# проверяем включен ли ознакомительный режим
if ($eval_limitation == 1 and $hide_banner != 1)
  {
	# если присутствует сохраненный лицензионный ключ
	if (glob($webcontrol_dir."lic/*.lic"))
	  {
		$telegram_evaluation_banner = $telegram_evaluation_banner_license_error;
	  }
	
	$parameters_text=$telegram_evaluation_banner.$parameters_text;
  }

# читаем время и дату регулятора
my $reg_date = &ebusctl("read -f $regulator_busname Date");
$reg_date = &return_empty_on_error($reg_date); 

# убираем возврат строки
$reg_date =~s /\x{0a}//g;

# читаем время регулятора
my $reg_time = &ebusctl("read -f $regulator_busname Time");
$reg_time = &return_empty_on_error($reg_time); 

# убираем возврат строки
$reg_time =~s /\x{0a}//g;

# дополнительная пустая строка - разделитель
my $extra_new_line = "";

# если нет ошибки чтения времени и даты
if ($reg_date ne "" and $reg_time ne "")
  {
	# выводим дату и время регулятора
	$parameters_text = $parameters_text."Время и дата регулятора: ".$reg_time." ".$reg_date."\n";
	$extra_new_line = "\n";
  }

# показываем количество дней с момента включения
my $result = `sudo awk '{print int(\$1/86400)}' /proc/uptime 2>&1`;

# если получили количество дней
if ($result =~/^[0-9]+$/)
  {
	# убираем возврат строки
	$result =~s /\x{0a}//g;
	
	$parameters_text = $parameters_text."Дней с момента включения Webcontrol: ".$result."\n";
	$extra_new_line = "\n";
  }	

$parameters_text = $parameters_text.$extra_new_line;

# давление в системе
my $system_pressure = &return_empty_on_error(&ebusctl("read -f $regulator_busname WaterPressure"));

if ($system_pressure eq "")
  {
	$system_pressure = "--";
  }
else
  {
	# убираем возврат строки
	$system_pressure =~s /\x{0a}//g;
  }

$parameters_text = $parameters_text."Давление в системе: ".$system_pressure." бар\n\n";


$parameters_text = $parameters_text."<b>Теплогенератор 1</b>\n"; 

# температура подачи теплогенератора
my $forward_line_temp = &prepare_heater_forward_return_temp(&return_empty_on_error(&ebusctl("read -f -n $heater_busname FlowTemp")));

$parameters_text = $parameters_text."Подающая линия: ".$forward_line_temp."°C\n";


# температура обратки теплогенератора
my $return_line_temp = &prepare_heater_forward_return_temp(&return_empty_on_error(&ebusctl("read -f -n $heater_busname ReturnTemp")));

$parameters_text = $parameters_text."Обратная линия: ".$return_line_temp."°C\n";

# статус теплогенератора
my $heater_state = &return_empty_on_error(&ebusctl("read -f -n $heater_busname Statenumber"));
my $state_code_description = "";

if ($heater_state eq "")
  {
	$heater_state = "--";
  }
else
  {
	# убираем возврат строки 
	$heater_state =~s /\x{0a}//g;

	# получаем код семейства
	my $heater_series_code = &read_regulator_option("heaterseriescode");

	# получаем расшифровку кода состояния
	my $status_code_text_description = &get_heater_status_description_by_family_statuscode($heater_series_code, $heater_state);

	# если есть расшифровка кода состояния
	if ($status_code_text_description ne "")
	  {
		# получаем расшифровку кода состояния
		$state_code_description = " - <i>".$status_code_text_description."</i>";
	  }		

	$heater_state = "S.".$heater_state.$state_code_description;
  }

$parameters_text = $parameters_text."Состояние теплогенератора: ".$heater_state."\n";

$parameters_text = $parameters_text."\n";

# проверяем включен ли ознакомительный режим
if ($eval_limitation == 0)
  {
	# если мы не в ознакомительном режиме то выводим сосчтояние теплогенераторов каскада
	$parameters_text = $parameters_text.&generate_cascade_heaters_status_for_tlgbot;
  }

# выводим температуры и режимы по включенным отопительным контурам

# счетчик отопительных контуров
my $this_hc_number = 1;

# счетчие показанных контуров
my $hc_counter = 0;

# в цикле читаем температуру отопительных контуров 
while ($this_hc_number <= 9)
  {
	# если контур включен то генерируем html  с ее статусом
	if (&read_regulator_option("hc".$this_hc_number."_present") eq "yes")
	  {
		if ($hc_counter < 1 or $eval_limitation == 0)
		  {
			# заголовок
			$parameters_text = $parameters_text."<b>Контур $this_hc_number</b>\n";
		
			# тип контура
			my $hc_type_code = &return_empty_on_error(&ebusctl("read -f $regulator_busname -n Hc".$this_hc_number."CircuitType"));
			$hc_type_code =~s /\x{0a}//g;
			if ($hc_type_code =~/^(0|1|2|3|4|5|6)$/)
			  {
				$parameters_text = $parameters_text."Тип: ".$hc_type{$hc_type_code}."\n";
			  } 
			
			# статус контура
			my $hc_status = "ошибка чтения";
			my $hc_status_code = &return_empty_on_error(&ebusctl("read -f $regulator_busname -n Hc".$this_hc_number."Status"));
			$hc_status_code =~s /\x{0a}//g;
			if ($hc_status_code ne "0" and $hc_status_code ne "") {$hc_status = "активен";} 
			elsif ($hc_status_code eq "0") {$hc_status = "неактивен";}

			# добавляем статус контура
			$parameters_text = $parameters_text."Статус: $hc_status\n";
		
			# текущая температура контура
			my $flow_temp = &return_empty_on_error(&ebusctl("read -f $regulator_busname Hc".$this_hc_number."FlowTemp"));
			if ($flow_temp eq "") {$flow_temp = "--";} else {chomp ($flow_temp); $flow_temp = &format_temperature($flow_temp);}

			# расчетная температура контура
			my $flow_temp_desired = &return_empty_on_error(&ebusctl("read -f $regulator_busname Hc".$this_hc_number."ActualFlowTempDesired"));
			if ($flow_temp_desired eq "") {$flow_temp_desired = "--";} else {chomp($flow_temp_desired); $flow_temp_desired = &format_temperature($flow_temp_desired);}

			# добавляем температуру контура
			$parameters_text = $parameters_text."Температура: ".$flow_temp."°C (расчетная: ".$flow_temp_desired."°C)\n" ;

			# статус насоса
			my $hc_pump_status = "---";
			my $hc_pump_status_code = &return_empty_on_error(&ebusctl("read -f $regulator_busname -n Hc".$this_hc_number."PumpStatus"));
			$hc_pump_status_code =~s /\x{0a}//g;
			if ($hc_pump_status_code eq "1") {$hc_pump_status = "ВКЛ";} 
			elsif ($hc_pump_status_code eq "0") {$hc_pump_status = "ВЫКЛ";}

			# добавляем состояние насоса
			$parameters_text = $parameters_text."Насос: ".$hc_pump_status."\n";

			# статус смесителя
			my $hc_mixer_status = "---";
			my $hc_mixer_staus_value = &return_empty_on_error(&ebusctl("read -f $regulator_busname -n Hc".$this_hc_number."MixerMovement"));
			$hc_mixer_staus_value =~s /\x{0a}//g;
			if ($hc_mixer_staus_value ne "")
			  {
				if (($hc_mixer_staus_value*1) == 0) {$hc_mixer_status = "НЕПОДВИЖЕН";} 
				elsif (($hc_mixer_staus_value*1) > 0) {$hc_mixer_status = "ОТКРЫВАЕТ";} 
				elsif (($hc_mixer_staus_value*1) < 0) {$hc_mixer_status = "ЗАКРЫВАЕТ";}
			  }

			# добавляем состояние смесителя
			$parameters_text = $parameters_text."Смеситель: ".$hc_mixer_status."\n\n";
		  }
		# увеличиваем счетчик показанных контуров
		$hc_counter += 1;
	  }
	# увеличиваем счетчик
	$this_hc_number += 1;
  }

# добавляем вывод пользовательских параметров
$parameters_text = $parameters_text.&generate_userparams_text_for_telegram;

# добавляем вывод состояния управляющих входов
$parameters_text = $parameters_text.&generate_gpio_status_text_for_telegram;

return $parameters_text;

}

# --------------------------------------------------------------------------------

# функция возвращает текст состояния входов GPIO устройства
# в случае ошибки чтения номера порта GPIO устройства (производится внутри функции) возвращает пусто 

sub generate_gpio_status_text_for_telegram {

# читаем номер порта gpio адаптера (если есть - то управление при помощи внешнего контакта включено)
my $port_number = &read_notifications_option("usb_gpio_extender_port_number");

# проверяем формат входных параметров
if ($port_number !~/^[0-9]{1,2}$/)
  {
	return "";
  }

# читаем состояние входов
my $current_input_states = &read_usb_gpio_inputs($port_number);

# инициализируем html состояния входов
my $inputs_text_status = "\n<b>Состояние управляющих входов:</b>\n";

# текст с названиями активных действий
my $inputs_action_names = "";

# в цикле считываем состояния входов
for (my $input_num = 6; $input_num <= 10; $input_num+=1)
  {
	# по умолчанию - выставляем ошибку чтения
	my $pin_text = "- ошибка чтения";

	
	my $this_pin_status = &extract_gpio_input_state($current_input_states,$input_num);
	
	# если вход разомкнут (логическая 1)
	if ($this_pin_status eq "1")
	  {
		$pin_text = "= разомкнут";
	  }
	elsif ($this_pin_status eq "0") # если вход замкнут (логический 0)
	  {
		$pin_text = "+ контакт замкнут";
		$inputs_action_names = $inputs_action_names.&get_enabled_action_name($input_num);
	  }
	
	my $space = "";
	
	if ($input_num != 10)
	  {
		$space = " ";
	  }
	
	# добавляем текст с состоянием входа
	$inputs_text_status = $inputs_text_status.$space.$input_num.$space.$pin_text."\n";
  }

if ($inputs_action_names ne "")
  {
	# заменяем <br> на \n
	$inputs_action_names =~ s/<br>/\n/g;
	$inputs_text_status = $inputs_text_status."\n".$inputs_action_names;
  }

return $inputs_text_status;

}

# --------------------------------------------------------------------------------

# функция содержит код чтения и изменения настроек действия при замыкании и размыкании управляющего контакта
# действие - выключение ГВС
# ничего не получает и не возвращает - просто выполняет часть кода, весь выходной HTML записывается в переменную $func_html

sub ext_contact_action_1_handle_settings {

return if ($input_received !~ /^(6|7|8|9|10)$/);

# обрабатывем сохранение настроек
if ($query->param('save_settings') eq "yes")
  {
	# если галочка установлена
	if ($query->param('only_off') eq "yes")
	  {
		$dbh->do("INSERT OR REPLACE INTO prcfnstor (input_number, optname, optvalue) VALUES (?, 'only_off_selected', 'yes')", undef, $input_received);
	  }
	else # галочка снята
	  {						
		$dbh->do("DELETE FROM prcfnstor WHERE input_number = ? AND optname = 'only_off_selected'", undef, $input_received);
	  }
  }					

# выключение кнопки сохраненгия гастроек
local $save_disabled="";

# по умолчанию состояние галочки "производить только выключение ГВС" - снято
local $only_off_selected = "";

# читаем текущие настройки галочки
my $checkbox_option_value = &read_action_settings_for_input($input_received, "only_off_selected");

if ($checkbox_option_value eq "yes")
  {
	$only_off_selected = " checked";
  }
elsif ($checkbox_option_value eq "")
  {
	$save_disabled = " disabled";
  }

# выводим HTML для настройки действия 
$func_html = join("",&ssi_include($page_templates_dir."70000_ext_contact_action_disable_HWC.html")); 

return;

}
 
# --------------------------------------------------------------------------------

# функция содержит код для обработки действий по включению / выключению ГВС
# получает номер входа, и текущий статус контакта 0 - замкнут, 1 - разомкнут и текущее действие (включение = "on_contact_close", выкл = "on_contact_open", пусто=нет действия) 
# возвращает диагностический текст (может быть пустым)

sub ext_contact_action_1_prc_code {

# чтение входных параметров
my $current_input_num = @_[0];
my $current_input_state = @_[1];
my $action_flag = @_[2];

# проверяем подключена ли шина
my $ebus_connected = (&check_ebus_adapter_present_connected_to_ebus)[1];

# если шина не подключена, то сразу возвращаем пусто т.к. далее по коду будет выводится ошибка чтения режима регулятора
# что нам не нужно, в случае если шина и так отключена (будет отправлено предупрежедние об отутствии связи по шине)
if ($ebus_connected ne "yes")
  {
	return "";
  }

# из-за отсутствия ответа от регулятора случаются ситуации (редко) приводящие к ошибке чтения
# чтобы избежать таких ситуаций он читается повторно через 5 секунд. всего делается 3 попытки чтения
# если все три попытки неудачные то только тогда выводится сообщение об ошибке

# инициализируем переменные
my $hwc_on = "";
my $hwc_changable = "";

# счетчик попыток чтения (в случае если один из параметров не прочитался)
my $number_of_attempts = 0;

while ($number_of_attempts < 3)
  {
	# получаем текущее состояние ГВС и можно ли его изменить
	($hwc_on, $hwc_changable) = &read_hwc_status;

	# выходим из цикла если возвращается все данные 
	last if ($hwc_on ne "" and $hwc_changable ne "");
    
	# ждем 5 секунд для повторения попытки чтения	
	sleep(5);

	# увеличиваем счетчик попыток
	$number_of_attempts +=1;
  }


# если ошибка - сразу выходим
if ($hwc_on eq "" or $hwc_changable eq "")
  {
	return "Никаких действий не выполнено из-за ошибки чтения состояния регулятора!";
  }

# далее в зависимости от action_flag выполняем разные действия


### действие - включение блокировки ГВС (по замыканию контакта) ###

if ($action_flag eq "on_contact_close")
  {
	# если необходимо восстановить режима ГВС то читаем и сохраням текущий режим
	if (&read_action_settings_for_input($current_input_num, "only_off_selected") eq "novalue")
	  {
		# читаем текущее состояния режима приготовления ГВС
		my $hwc_mode = &get_zone_mode_number("hwc");
	  
		if ($hwc_mode =~ /^(0|1|2)$/)
		  {
			# сохраняем значение 
			$dbh->do("INSERT OR REPLACE INTO prcfnstor (input_number, optname, optvalue) VALUES (?, 'hwc_mode', ?)", undef, $current_input_num, $hwc_mode);

		  }
	  }
	
	# далее проверяем состояние ГВС
	if ($hwc_on eq "0") # ГВС уже выключен	
	  {
		# сохраняем факт переключения контакта в замкнутое состояние (и запуска режима выкл гвс) в БД
		$dbh->do("UPDATE extcontact SET laststate = 1 WHERE input_number = ? AND prcfnid = 1", undef, $current_input_num);


		return "Режим блокировки приготовления горячей воды активен.";
	  }
	elsif ($hwc_on eq "1") # ГВС включен	
	  {
		# проверяем, можем ли мы изменить режим ГВС
		if ($hwc_changable eq "0") # нельзя изменить режим ГВС	
		  {
			return "Невозможно включить блокировку приготовления горячей воды из-за текущего режима работы регулятора! Попытки включить блокировку будут продолжены.";
		  }
		elsif ($hwc_changable eq "1") # можно изменить режим работы ГВС
		  {
			# отключаем специальный режим
			&ebusctl("write $regulator_busname HwcSFMode 0");
			sleep(1);
			
			# выключаем ГВС
			&ebusctl("write $regulator_busname HwcOpMode 0");
			sleep(1);
			
			my $reread_hwc_on = (&read_hwc_status)[0];
			
			# проверяем выключен ли ГВС
			if ($reread_hwc_on eq "0")
			  {
				# сохраняем факт переключения контакта в замкнутое состояние (и запуска режима выкл гвс) в БД
				$dbh->do("UPDATE extcontact SET laststate = 1 WHERE input_number = ? AND prcfnid = 1", undef, $current_input_num);

				return "Режим блокировки приготовления горячей воды включен.";
			  }
			else
			  {
				return "Произошла ошибка при включении блокировки приготовления горячей воды! Попытки включить блокировку будут продолжены.";
			  }
		  }
	  }
  }


### действие - восстановление работы ГВС (по размыканию контакта) ###

if ($action_flag eq "on_contact_open")
  {
	# читаем настройку необходимости восстановления режима ГВС
	my $do_not_restore_hwc_mode = &read_action_settings_for_input($current_input_num, "only_off_selected");
	
	# если не требуется восстановление режима.
	if ($do_not_restore_hwc_mode eq "yes") 
	  {
		# сохраняем факт переключения контакта в разомкнутое состояние (и отмены режима выкл гвс) в БД
		$dbh->do("UPDATE extcontact SET laststate = 0 WHERE input_number = ? AND prcfnid = 1", undef, $current_input_num);
	
		return "Режим блокировки приготовления горячей воды отменен.";
	  }
	elsif ($do_not_restore_hwc_mode eq "novalue") # если требуется восстановление запомненного режима ГВС
	  {
		# проверяем, можем ли мы изменить режим ГВС
		if ($hwc_changable eq "0") # нельзя изменить режим ГВС	
		  {
			return "Невозможно восстановить состояние приготовления горячей воды из-за текущего режима работы регулятора! Попытки восстановления состояния будут продолжены.";
		  }
		elsif ($hwc_changable eq "1") # можно изменить режим работы ГВС
		  {
			# читаем запомненный режим ГВС
			my $saved_hwc_opmode = &read_action_settings_for_input($current_input_num, "hwc_mode");
		  						
			# если чтение прошло успешно то восстанавливаем режим
			if ($saved_hwc_opmode =~ /^(0|1|2)$/)
			  {
				# отключаем специальный режим ГВС
				&ebusctl("write $regulator_busname HwcSFMode 0");
				sleep(1);

				# восстанавливаем режим ГВС
				&ebusctl("write $regulator_busname HwcOpMode $saved_hwc_opmode");
				sleep(1);

				# далее проверяем значения HwcSFMode и HwcOpMode

				# читаем специальные режим для зоны
				my $hwc_sfmode = &get_zone_sfmode_number("hwc");
				
				# читаем режим работы зоны ГВС
				my $hwc_mode =  &get_zone_mode_number("hwc");
				
				# если состояние ГВС воостановлено и спец. режим ГВС выключен, то процедура восстановления состояния ГВС успешна
				if ($hwc_sfmode eq "0" and $hwc_mode eq $saved_hwc_opmode)
				  {
					# сохраняем факт переключения контакта в разомкнутое состояние (и отмены режима выкл гвс) в БД
					$dbh->do("UPDATE extcontact SET laststate = 0 WHERE input_number = ? AND prcfnid = 1", undef, $current_input_num);
					
					return "Состояние приготовления горячей воды восстановлено на момент замыкания контакта. Если в этот момент был активен специальный зональный режим работы ГВ, то он был выключен.";
				  }
				else
				  {
					return "Ошибка при восстановлении состояния приготовления горячей воды. Попытки восстановления состояния будут продолжены."
				  }
			  }
			else
			  {
				# сохраняем факт переключения контакта в разомкнутое состояние (и отмены режима выкл гвс) в БД
				$dbh->do("UPDATE extcontact SET laststate = 0 WHERE input_number = ? AND prcfnid = 1", undef, $current_input_num);
				
				return "Режим блокировки приготовления горячей воды отменен. Состояние приготовления горячей воды не восстановлено из-за ошибки чтения БД.";
			  }
		  }
	  }
  }


### состояние контакта не изменилось со времени последней проверки но при этом управляющий контакт замкнут (состояние=0)###

if ($action_flag eq "" and $current_input_state eq "0")
  {
	# если ГВС включен
	if ($hwc_on eq "1") 	
	  {
		# проверяем, можем ли мы изменить режим ГВС
		if ($hwc_changable eq "0") # нельзя изменить режим ГВС	
		  {
			return "При замкнутом управляющем контакте блокировки ГВС не было выключено приготовление горячей воды. Выключение приготовления ГВ не может быть осуществлено из-за текущего режима работы регулятора! Попытки выключения ГВС будут продолжены.";
		  }
		elsif ($hwc_changable eq "1") # можно изменить режим работы ГВС
		  {
			# отключаем специальный режим
			&ebusctl("write $regulator_busname HwcSFMode 0");
			sleep(1);
			
			# выключаем ГВС
			&ebusctl("write $regulator_busname HwcOpMode 0");
			sleep(1);
			
			my $reread_hwc_on = (&read_hwc_status)[0];
			
			# проверяем выключен ли ГВС
			if ($reread_hwc_on eq "0")
			  {
				return "При замкнутом управляющем контакте блокировки ГВС не было выключено приготовление горячей воды. Выключение приготовления ГВ произведено успешно.";
			  }
			else
			  {
				return "При замкнутом управляющем контакте блокировки ГВС не было выключено приготовление горячей воды. При выключении приготовления горячей воды произошла ошибка! Попытки выключения ГВС будут продолжены.";
			  }
		  }
	  }
  }

return "";

}

# --------------------------------------------------------------------------------

# функция возвращает 2 параметра: включено ли приготовление горячей воды: ("1"-вкл|"0"-выкл) и можно ли при текущем состоянии регулятора включить / выключить приготовление ГВ:("1"-можно|"0"-нельзя)
# в случае ошибки возвращает "",""

sub read_hwc_status {

# читаем дату регулятора
my $reg_date = &return_empty_on_error(&ebusctl("read -f $regulator_busname Date")); 

$reg_date =~ s/\x{0a}//g;

# проверяем не включен ли один из глобальных режимов регулятора
my $global_mode = (&check_regulator_global_mode($reg_date))[0]; 

if ($global_mode eq "") # ошибка чтения глобального режима
  {
	return "","";
  }
elsif ($global_mode =~ /^(off|daysaway)$/) # регулятор в режиме "система выкл" или "отсутствие" (отпуск)
  {
	return "0","0";
  }
elsif ($global_mode eq "daysathome") # регулятор в режиме "Планирование дней я дома"
  {
	return "1","0";
  }
elsif ($global_mode eq "none") # нет включенных глобальных режимов
  {
	# читаем специальные режим для зоны
	my $hwc_sfmode = &get_zone_sfmode_number("hwc");
	
	# читаем режим работы зоны ГВС
	my $hwc_mode =  &get_zone_mode_number("hwc");
	
	# если нет спецрежимов и гвс выкл - то это гарантирует что гвс выключена, в других ситуациях считаем что ГВС включено.
	if ($hwc_sfmode eq "0" and $hwc_mode eq "0")
	  {
		return "0","1";
	  }
	elsif ($hwc_sfmode ne "" and $hwc_mode ne "")
	  {
		return "1","1";
	  }
  }

return "","";

}

# --------------------------------------------------------------------------------

# функция производит автоматическую коррекцию даты и времени регулятора
# все операции производит внутри себя - ничего не возвращает

# т.к. выяснилось что при установке только времени на 700 регуляторе не работает переключение теплогенераторов в каскаде
# теперь выставляется не только время, но и дата

sub autocorrect_date_time {

# подключаем модуль проверки даты
use Date::Pcalc qw( check_date Delta_Days );

# флаг расхождения даты
my $date_mismatch = 0;

# начинаем с чтения текущей даты регулятора
my $regulator_date = &return_empty_on_error(&ebusctl("read -f $regulator_busname Date"));

# убираем возврат строки
$regulator_date =~s /\x{0a}//g;

# если смогли прочитать дату то сверяем ее с текущей	
if ($regulator_date ne "")
  {
	# получаем день месяц год регулятора
	my ($reg_day,$reg_month,$reg_year) = split(/\./, $regulator_date );

	# проверяем правильность даты
	if (check_date($reg_year,$reg_month,$reg_day) == 1 )
	  {
		# читаем текущий год месяц и день
		my $current_year = (localtime(time))[5] + 1900;
		my $current_month = (localtime(time))[4] + 1;
		my $current_day = (localtime(time))[3];

		# вычисляем разницу в днях 
		my $days_diff = Delta_Days($reg_year,$reg_month,$reg_day,$current_year,$current_month,$current_day);

		# если дата не совпадает то пытаемся записать текущую дату
		if ($days_diff != 0)
		  {
			$date_mismatch = 1;
		  }
	  }
  }

# читаем время регулятора
my $regulator_time = &return_empty_on_error(&ebusctl("read -f $regulator_busname Time"));

# убираем возврат строки
$regulator_time =~s /\x{0a}//g;

# если считали время регулятора
if ($regulator_time ne "")
  {
	# получаем чч мм сс
	my ($regulator_hh, $regulator_mm, $regulator_ss) = split (/:/, $regulator_time);	

	# переводим время регулятора в секнды
	my $regulator_seconds = $regulator_hh*3600 + $regulator_mm*60 + $regulator_ss*1;

	# получаем текущее время в секундах 
	my $local_time_seconds = (localtime(time))[2]*3600 + (localtime(time))[1]*60 + (localtime(time))[0]*1;

	# при расхождении времени или расхождении даты, пытаемся выставить часы и дату регулятора
	if (abs($regulator_seconds-$local_time_seconds) > $max_allowed_seconds_mismatch or $date_mismatch == 1)
	  {
		# формируем текущее время
		my $new_time = sprintf("%02d", (localtime(time))[2]).":".sprintf("%02d", (localtime(time))[1]).":".sprintf("%02d", (localtime(time))[0]);

		# из-за внутренних процессов регулятора автоматическая синхронизация не производится в 12:00 и 00:00 (в полдень и в полночь)
		# т.к. из-за этого в 700-м сбивается чредование работы котлов в каскаде 
		if ($new_time !~/^00\:00/ and $new_time !~/^12\:00/)
		  {
			# записываем текущее время в регулятор
			&ebusctl("write $regulator_busname Time ".$new_time);
			
			# формируем текущую дату
			my $new_date = sprintf("%02d", (localtime(time))[3]).".".sprintf("%02d", ((localtime(time))[4]+1)).".".sprintf("%04d", ((localtime(time))[5]+1900));
			
			# записываем текущую дату в регулятор
			&ebusctl("write $regulator_busname Date ".$new_date);
		  }
	  }
  }

return;

}

# --------------------------------------------------------------------------------

# функция возвращает значение отностительной влажности воздуха
# получает индекс (значение) привязки зоны, 
# 0=none; 1=VRC700 2=VR91.1 3=VR91.2 4=VR91.3.....9=VR91.8
# если зона не привязана и в случае ошибки возвращает ""

sub get_room_humidity_for_zone_mapping {

# чтение входных параметров
my $this_zone_mapping = @_[0];

my $ebusd_cmd = "";

# привязан VRC700
if ($this_zone_mapping == 1)
  {
	$ebusd_cmd = "RoomHumidity";
  }
elsif ($this_zone_mapping=~/^(2|3|4|5|6|7|8|9)$/) # привязан один из VR91
  {
	$ebusd_cmd =  "VR91addr".($this_zone_mapping*1-1)."RoomHumidity";
  }
else
  {
	return "";
  }

# читаем относительную влажность
my $this_humidity = &return_empty_on_error(&ebusctl("read -f $regulator_busname -n ".$ebusd_cmd));

# убираем возврат строки
$this_humidity =~s /\x{0a}//g;

if ($this_humidity !~/^[0-9]{1,3}$/)
  {
	return "";
  }

return $this_humidity;

}

# --------------------------------------------------------------------------------

# функция читает наружнюю температуру
# в случае ошибки возвращает "--"

sub get_outside_temp {

# читаем температуру из регулятора (т.к. может быть настроен сдвиг)
my $outside_temp = &ebusctl("read -f $regulator_busname DisplayedOutsideTemp");

# если ошибка то пусто
$outside_temp = &return_empty_on_error($outside_temp);

# при ошибке выводим прочерки
if ($outside_temp eq "")
  {
	return "--";
  }
 
 $outside_temp = &format_temperature($outside_temp);
 
return $outside_temp;

}

# --------------------------------------------------------------------------------

# функция создает html код строк для выбора режима работы фукции защиты от легионелл
# получает число от 0 до 8 (всегда должна получать валидное значение!)

sub generate_legionella_working_mode_list_html {

my $legionella_mode = @_[0];
my $options_html = "";

my $mode_code = 0;

while ($mode_code <= 8)
  {
	my $this_selected = "";
	my $selected_sign = "";
	my $mode_name = "";

	if ($mode_code == $legionella_mode)
	  {
		$this_selected = " selected";
		$selected_sign = " (текущая настройка)";
	  }

	if ($mode_code == 0)
	  {
		$mode_name = "не выполнять";
	  }
	elsif ($mode_code == 8)
	  {
		$mode_name = "ежедневно";
	  }
	else
	  {
		$mode_name = $rusweekdays{$mode_code};
	  }

	# добавляем строку опций
	$options_html = $options_html.'<option value="'.$mode_code.'"'.$this_selected.'>'.$mode_name.$selected_sign."</option>\n";

	# увеличиваем код режима функции
	$mode_code += 1;
  }

return $options_html;

}

# --------------------------------------------------------------------------------

# функция создает html код строк для выбора времени запуска ф-ции защиты от легионелл
# получает время в формате ЧЧ:ММ:CC

sub generate_legionella_time_selection_list_html {

my $legionella_time = @_[0];
my $options_html = "";

my $timeslot = 0;
my $time = 0;
my $match_flag = 0;

while ($time < 1440)
  {
	my $hour = int($time/60);
	my $min = $time - ($hour*60); 

	my $slot_time = sprintf("%02d",$hour).":".sprintf("%02d",$min).":00";

	my $this_selected = "";
	my $selected_sign = "";

	if ($slot_time eq $legionella_time)
	  {
		$this_selected = " selected";
		$selected_sign = " - текущее";
		$match_flag = 1;
	  }

	# добавляем строку опций
	$options_html = $options_html.'<option value="'.$timeslot.'"'.$this_selected.'>'.sprintf("%02d",$hour).":".sprintf("%02d",$min).$selected_sign."</option>\n";

	# увеличиваем время и номер интервала
	$time += 10;
	$timeslot += 1;
  }

if ($match_flag == 0)
  {
	$options_html = '<option value="" selected>не определено - текущее</option>'."\n".$options_html;
  }

return $options_html;

}

# --------------------------------------------------------------------------------

1;