# файл содержащий все общие подпрограммы и данные необходимые для управления данным регулятором
# VRC720

# хэш из режимов работы зоны
$zone_operation_mode{0} = "Выкл";
$zone_operation_mode{1} = "Рег.по врем.";
$zone_operation_mode{2} = "Вручную";

# хэш из специальных режимов работы зоны
$zone_sfmode{1} = "проветривание";
$zone_sfmode{2} = "вечеринка";
$zone_sfmode{3} = "кратковр. изменение темп.";
$zone_sfmode{4} = "один день не дома";
$zone_sfmode{5} = "один день дома";
$zone_sfmode{6} = "разовый нагрев ГВС";

# режим отсутствие
$zone_sfmode{"away"} = "отсутствие";

# глобальный режим регулятора
$zone_sfmode{"off"} = "система ВЫКЛ.";

# хэш из имен иконок для режимов работы зоны
$zone_operation_mode_icon{0} = "off.svg";
$zone_operation_mode_icon{2} = "hand.svg";
$zone_operation_mode_icon{"day"} = "sun_filled.svg";
$zone_operation_mode_icon{"night"} = "moon.svg";

# хэш из режимов работы ГВС
$hwc_operation_mode{0} = "Выкл";
$hwc_operation_mode{1} = "Рег.по врем.";
$hwc_operation_mode{2} = "Вручную";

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
$hc_type{4} = "пов. темп. обрат. линии";
$hc_type{5} = "бассейн";
$hc_type{6} = "циркуляция";


# хэш с шаблонами команд для телеграм бота {название_команды}=регулятное выражение для ее поиска в тексте запроса к боту
# команды специфические для управления данным типом регулятора
$bot_commands{"daysaway"} = qr/^отпуск \d{1,2}\.\d{1,2}\.\d{4} \d{1,2}\:\d{1,2}(| температура \d{1,2}(|\.\d{1,2}|,\d{1,2}))$/;
$bot_commands{"off"} = qr/^система выкл$/;
$bot_commands{"offactiveglobalmode"} = qr/^обычный режим$/;
$bot_commands{"params"} = qr/^параметры$/;
$bot_commands{"report"} = qr/^отч(е|ё)т$/;

# хэши для генерации справки по командам бота (специфичным для данного регулятора)
# индекс начинается с 5 (т.к. четыре команды уже добавлены в этот хэш в файле config.cgi)
# сортировка при выводе справки идет по индексу
$bot_commands_help_cmdname{5} = "система выкл";
$bot_commands_help_cmddesc{5} = 'Активирует режим "система выкл. защита от замерзания активна". Если в момент активации для одной или нескольких отопительных зон или приготовления горячей воды был запланирован или активен режим "отсутствие", то никаких действий не производится и выводится соответствующее предупреждение. Чтобы отменить активные или запланированные режимы "отсутствие" воспользуйтесь веб-интерфейсом.';

$bot_commands_help_cmdname{6} = "отпуск ДД.ММ.ГГГГ ЧЧ:ММ\nотпуск ДД.ММ.ГГГГ ЧЧ:ММ температура Х";
$bot_commands_help_cmddesc{6} = 'Активирует режим "отсутствие" для всех настроенных в программе зон по указанные дату и время (включительно). Текущее состояние режима "отсутствие" не учитывается. Если в команде указана температура, то она будет поддерживаться в этом режиме во всех отопительных зонах. Температура X указывается как однозначное или двузначное число в диапазоне от 5 до 30 с шагом 0.5 градуса, (можно использовать как точку так и запятую т.е. значения 18.5 и 18,5 будут правильно распознаны, целые значения вводятся без .0 или ,0 на конце). Если температура не указана, то применяются последние использованные значения для данного режима, сохраненные в регуляторе индивидуально для каждой отопительной зоны. Если в момент активации данного режима был активен режим "система ВЫКЛ", то режим не включается и выводится предупреждение.';

$bot_commands_help_cmdname{7} = "обычный режим";
$bot_commands_help_cmddesc{7} = 'Отменяет режим "система выкл. защита от замерзания активна" и все активные режимы "отсутствие". Если данные режимы не активны, то никаких действий не производится. Отмена запланированных режимов "отсутствие", неактивных во время выполнения данной команды не производится.';

$bot_commands_help_cmdname{8} = "параметры";
$bot_commands_help_cmddesc{8} = 'Выводит информацию о параметрах системы аналогичную той, что представлена в веб-интерфейсе на странице "Параметры". Также выводятся настроенные пользователем параметры, представленные на этой странице.';

$bot_commands_help_cmdname{9} = "отчет\nотчёт";
$bot_commands_help_cmddesc{9} = 'Выполняет команды "статус" и "параметры" и возвращет объединенный ответ от этих команд.';


# хэши с именами и описанием действий, доступных при срабатывнии внешнего контакта
# действия специфичны для данного регулятора
# идентификатор действия - целое число, начинается с 1

#$ext_contact_action_nametext{1} = "блокировка ГВС";
#$ext_contact_action_desctext{1} = 'ПРИ ИСПОЛЬЗОВАНИИ ДАННОГО ДЕЙСТВИЯ СЛЕДУЕТ ИЗБЕГАТЬ ВКЛЮЧЕНИЯ ЛЮБЫХ ГЛОБАЛЬНЫХ РЕЖИМОВ РАБОТЫ РЕГУЛЯТОРА! Работа данного действия зависит от режима в котором находится регулятор. Если допускается текущим режимом работы регулятора, то при замыкании управляющего контакта режим приготовления горячей воды (ГВ), устанавливается в ВЫКЛ. Если при этом был активен один из специальных зональных режимов приготовления ГВ (1x загрузка накопителя, вечеринка и т.д.), то он выключается. При последующем размыкании управляющего контакта, в зависимости от настроек действия либо восстанавливается режим приготовления ГВ, действоваший на момент замыкания контакта, либо не производится никаких действий. Если при восстановлении режима приготовления ГВ был активен один из специальных зональных режимов приготовления ГВ (1x загрузка накопителя, вечеринка и т.д.), то он выключается. Во время действия режима блокировки ГВ (управляющий контакт замкнут) происходит проверка состояния приготовления ГВ, и если обнаруживается что приготовление ГВ включено, то производится попытка выключения ГВ с отправкой соответствующего уведомления.';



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

if ($zone_number  !~/^\d{1}$/)
  {
	return "";
  }

my $zone_name = "";

# читаем имя зоны
# есть два варианта - длинное имя 2х5 символов из двух регистров или 1х6 символов из shortname (тогда второй регистр zname2 при опросе будет пустой)

# сначала читаем второй сегмент имени с опцией -v т.к. новая версия EBUSD при чтении пустого значения возвращает "done"
my $zone_name2 = &return_empty_on_error(&ebusctl("read -f $regulator_busname -v z".$zone_number."name2"));

# убирем возврат строки из имени зоны
$zone_name2 =~s /\x{0a}//g;

# убираем все до символа равно вместе с этим символом
$zone_name2 =~ s/^.+=//g; 


if ($zone_name2 eq "") # если имя зоны не больше 6 символов
  {
	# читаем короткое имя зоны
	$zone_name = &return_empty_on_error(&ebusctl("read -f $regulator_busname -v z".$zone_number."Shortname"));

	# убирем возврат строки 
	$zone_name =~s /\x{0a}//g;

	# убираем все до символа равно вместе с этим символом
	$zone_name =~ s/^.+=//g; 
	

	if ($zone_name eq "") 
      {
		return "";
	  }

	# убираем последние пробелы
	$zone_name =~ s/ +$//g;

	# убираем первые пробелы
	$zone_name =~ s/^ +//g;

	return $zone_name;
  }
else # имя зоны больше 6 символов
  {
	# читаем первый сегмент
	my $zone_name1 = &return_empty_on_error(&ebusctl("read -f $regulator_busname -v z".$zone_number."name1"));
	  
  	# убирем возврат строки из первого сегмента имени зоны
	$zone_name1 =~s /\x{0a}//g;
	
	# убираем все до символа равно вместе с этим символом
	$zone_name1 =~ s/^.+=//g; 
	
	
	# убираем начальные пробелы из первого сегмента и конечные пробелы из второго сегмента
	$zone_name2 =~ s/ +$//g;
	$zone_name1 =~ s/^ +//g; 

	# формируем полное имя зоны 
	$zone_name = $zone_name1.$zone_name2;
  }

return $zone_name;

}

#-----------------------------------------------------------------------------------


# функция создает html код строк с температурой в поле выбора желаемой температуры (для отопительной зоны)
# если получает значение температуры то помечает его как выбранное  

sub generate_zone_temperature_selection_string_list_html {

# чтение входных параметров
my $current_temperature = @_[0];

if ($current_temperature !~/^\d{1,2}(|\.0|\.5)$/)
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

if ($selected_timeslot !~/^\d+$/)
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

#-----------------------------------------------------------------------------------

# функция возвращает для выбранного дня массив из данных временных окон для отопительных зон, программ приготовления ГВС и программ циркуляции 
# каждый элемент массива - даные временного окна (с температурой или без)
# получает тип отопительной зоны (номер|hwc|circ) и день недели: 1-пнд. 7-вск.
# если нет временных окон возвращает "notimeslots"
# в случае ошибки возвращает ""

sub get_time_windows_data {

# чтение входных параметров
my $this_zone_type = @_[0];
my $week_day       = @_[1];

my $regulator_zone_name = "";

# в зависимости от типа зоны читаем разные переменные регулятора
if ($this_zone_type =~/^\d{1}$/)
  {
	$regulator_zone_name = "z".($this_zone_type*1)."HTimer.";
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
	return "";
  }

# проверям формат дня недели
if ($week_day !~/^(1|2|3|4|5|6|7)$/)
  {
	return "";
  }

# читаем количество временных окон для каждого дня недели
my $time_windows_for_weekdays = &return_empty_on_error(&ebusctl("read -f $regulator_busname ".$regulator_zone_name."TimeSlotsPerWeekday"));

# убирем возврат строки из ответа
$time_windows_for_weekdays =~s /\x{0a}//g;

# проверям формат кол-ва временных окон для недели
if ($time_windows_for_weekdays !~/^(?:\d{1,2};){6}\d{1,2}$/)
  {
	return "";
  }

# получаем количество временных окон для выбранного дня недели
my $timeslots_cnt = (split(/;/, $time_windows_for_weekdays))[($week_day*1-1)];

# превращаем тип переменной в цифру
$timeslots_cnt = $timeslots_cnt*1;

if ($timeslots_cnt == 0)
  {
	return "notimeslots";
  }

# счетчик временных окон
my $slot_cnt = 0;

# счетчик найденных временных окон
my $found_slot_cnt = 0;

# инициализируем массив со значениями временных окон
my @timewindows_data_array = ();

# читаем временные окна и заполняем соответствующий массив
while ($slot_cnt < $timeslots_cnt)
     {
		# читаем данные временного окна
		my $time_window_data = &ebusctl("read -f $regulator_busname -i $slot_cnt ".$regulator_zone_name.$weekdays{$week_day});
		
		# убирем возврат строки из ответа
		$time_window_data =~s /\x{0a}//g;
		
		# в зависимости от типа зоны использум разные проверки формата ответа
		if (($this_zone_type =~/^\d{1}$/ and $time_window_data =~/^(\d{2}:\d{2});(\d{2}:\d{2});\d{1,2}\.\d$/) or ($this_zone_type =~/^(hwc|circ)$/ and $time_window_data =~/^(\d{2}:\d{2});(\d{2}:\d{2})$/))
		  {
			# если длительность окна не нулевая то добавляем его 
			if (((&hr_min_to_seconds($2))*1 - (&hr_min_to_seconds($1))*1) > 0)
			  {
				# добавляем данные в массив
				$timewindows_data_array[$found_slot_cnt] = $time_window_data;				
				
				# увеличиваем счетчик найденных окон
				$found_slot_cnt += 1;
			  }
		  }
		
		# увеличиваем счетчик окон
		$slot_cnt += 1;
     }

# если количество "правильных" слотов совпало с количеством предварительно считанных то возвращаем массив
if ($found_slot_cnt ==  $timeslots_cnt)
  {
	return @timewindows_data_array;
  }

# несовпадение количества временных окон
return "";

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

if ($current_temperature !~/^\d{2}$/)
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
if ($regulator_err_status =~ /^\d+$/) # есть код ошибки регулятора
  {
	my $regulator_error_code_description = "расшифровка кодов ошибок регулятора недоступна";
	
	# подключаем файл с кодами ошибок регулятора
	eval {require $webserver_root_dir."cgi-bin/db/720_errcodes.cgi";};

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
if ($heater_err_status =~ /^\d+$/) # есть код ошибки теплогенератора 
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
		if ($cascade_heater_err_status =~ /^\d+$/) # есть код ошибки теплогенератора 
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
if ($regulator_err_status =~ /^\d+$/) # есть код ошибки регулятора
  {
	# подключаем файл с кодами ошибок регулятора
	eval {require $webserver_root_dir."cgi-bin/db/720_errcodes.cgi";};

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
if ($heater_err_status =~ /^\d+$/) # есть код ошибки теплогенератора 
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
		if ($cascade_heater_err_status =~ /^\d+$/) # есть код ошибки теплогенератора 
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

# функция читает текущий глобальный режим регулятора
# если система выкл то возвращает условный код режима "off", 
# если система включена то возвращает "none" 
# при ошибке возвращает пусто

sub check_regulator_global_mode {

# сначала проверяем не выключена ли система
my $system_off = &ebusctl("read -f -n $regulator_busname GlobalSystemOff");

# если ошибка то пусто
$system_off = &return_empty_on_error($system_off);

# убирем возврат строки
$system_off =~s /\x{0a}//g;

if ($system_off eq "1")
  {
	return "off";
  }

if ($system_off eq "0")
  {
	return "none";
  }

# если дошли до конца значит ошибка 
return "";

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
if ($this_zone_type =~/^\d{1}$/)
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

# функция читает и возвращает код статуса зоны
# получает либо номер зоны, либо hwc для горячей воды
# в случае ошибки возвращает ""

sub get_zone_status_code {

# чтение входных параметров
my $this_zone_type = @_[0];

# имя зоны для запроса
my $regulator_zone_name = "";

# в зависимости от типа зоны читаем разные переменные регулятора
if ($this_zone_type =~/^\d{1}$/)
  {
	$regulator_zone_name = "z".$this_zone_type;
  }
elsif ($this_zone_type eq "hwc")
  {
	$regulator_zone_name = "Hwc";
  }
else
  {
	return "";
  }

# читаем статус
my $zone_status_code = &return_empty_on_error(&ebusctl("read -f $regulator_busname -n ".$regulator_zone_name."Status"));

# убираем возврат строки
$zone_status_code =~s /\x{0a}//g;

if ($zone_status_code !~/^\d{1,2}$/)
  {
	return "";
  }

return $zone_status_code;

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


# функция получает дату и время начала и окончания режима и текущую дату и время регулятора
# возвращает "yes" если режим запланирован и "no" если не запланирован.
# при ошибке возвращает ""

sub check_mode_scheduled {

# подключаем модуль проверки дат
use Date::Pcalc qw( check_date check_time Delta_DHMS );

# чтение входных параметров
my $mode_start_date = @_[0];
my $mode_start_time = @_[1];

my $mode_end_date   = @_[2];
my $mode_end_time   = @_[3];

my $regulator_date  = @_[4];
my $regulator_time  = @_[5];

# получаем день месяц год начала режима
my ($mode_start_day,$mode_start_month,$mode_start_year) = split(/\./, $mode_start_date);

# получаем часы минуты секунды начала режима
my ($mode_start_hr,$mode_start_min,$mode_start_sec) = split(/:/, $mode_start_time);

# получаем день месяц год конца режима
my ($mode_end_day,$mode_end_month,$mode_end_year) = split(/\./, $mode_end_date);

# получаем часы минуты секунды окончания режима
my ($mode_end_hr,$mode_end_min,$mode_end_sec) = split(/:/, $mode_end_time);

# получаем день месяц год регулятора
my ($reg_day,$reg_month,$reg_year) = split(/\./, $regulator_date );

# получаем часы минуты секунды регулятора
my ($reg_hr,$reg_min,$reg_sec) = split(/:/, $regulator_time);

# проверяем правильность дат
if (check_date($reg_year,$reg_month,$reg_day) != 1 or check_date($mode_start_year,$mode_start_month,$mode_start_day) != 1 or check_date($mode_end_year,$mode_end_month,$mode_end_day) != 1)
  {
	return "";
  }

# проверяем правильность времени
if (check_time($reg_hr,$reg_min,$reg_sec) != 1 or check_time($mode_start_hr,$mode_start_min,$mode_start_sec) != 1 or check_time($mode_end_hr,$mode_end_min,$mode_end_sec) != 1)
  {
	return "";
  }

# флаг актвности режима
my $mode_active = 0;

# проверяем разницу дней, часов, минут, секнд конца и начала режима (если она равна 0 то режим не работает)
my ($Dd,$Dh,$Dm,$Ds) = Delta_DHMS($mode_start_year,$mode_start_month,$mode_start_day, $mode_start_hr,$mode_start_min,$mode_start_sec, $mode_end_year,$mode_end_month,$mode_end_day, $mode_end_hr,$mode_end_min,$mode_end_sec);

# если есть положительная разница хотя бы в одном параметре то режим активен
if ($Dd > 0)
  {
	$mode_active = 1;
  }
elsif($Dd == 0)
  {
	if ($Dh > 0)
	  {
		$mode_active = 1;
	  }
	elsif($Dh == 0)
	  {
		if ($Dm > 0)
		  {
			$mode_active = 1;
		  }
		elsif($Dm == 0 and $Ds > 0 )
		  {
			$mode_active = 1;
		  }
	  }	  
   }

# нулевая или отрицательная длительность режима (он не запланирован)
if ($mode_active == 1)
  {
	# далее проверяем разницу дней, часов, минут, секнд между датой / временем регулятора и датой / временем начала режима 
	my ($SDd,$SDh,$SDm,$SDs) = Delta_DHMS($reg_year,$reg_month,$reg_day, $reg_hr,$reg_min,$reg_sec, $mode_start_year,$mode_start_month,$mode_start_day, $mode_start_hr,$mode_start_min,$mode_start_sec);

	# если есть положительная разница хотя бы в одном параметре то режим запланирован
	if ($SDd > 0)
	  {
		return "yes";
	  }
	elsif($SDd == 0)
	  {
		if ($SDh > 0)
		  {
			return "yes";
		  }
		elsif($SDh == 0)
		  {
			if ($SDm > 0)
			  {
				return "yes";
			  }
			elsif($SDm == 0 and $SDs > 0 )
			  {
				return "yes";
			  }
		  }	  
	   }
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
if ($date_to_check !~/^\d{1,2}\.\d{1,2}\.\d{4}$/)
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

# функция получает время в формате "чч:мм"
# проверяет формат и возвращает 3 переменные: сообщение об ошибке(пусто если все норм), чч, мм (будут пустые если ошибка)

sub check_time_format {

my $time_to_check = @_[0];

# убираем пробелы
$time_to_check  =~ s/ +//g;

# проверяем формат даты
if ($time_to_check !~/^\d{1,2}:\d{1,2}$/)
  {
	return "неверный формат времени","","";
  }

# получаем дмг
my ($hr,$min) = split(/:/, $time_to_check);
	
if (check_time($hr,$min,0) != 1)
  {
	return "неверное время","","";
  }

return ("",$hr,$min);

}

#-----------------------------------------------------------------------------------

# функция пытается активировать режим "система выкл". возвращает текст диагностики.
# в случае успеха возвращает две текстовых переменных (сообщение для пользователя, уведомление для остальных пользователей)
# никаких параметров не получает

sub run_bot_cmd_off{

# инициализируем сообщение об ошибке
my $return_text = 'Произошла внутренняя ошибка при активации режима "система ВЫКЛ".';

# проверяем включен ли режим "система ВЫКЛ"
my $global_mode = &check_regulator_global_mode; 

# ошибка при чтении режима регулятора
if ($global_mode eq "")
  {
	return $return_text;
  }

if ($global_mode eq "off")
  {
	return 'Выполнение команды не требуется: режим <b>"система ВЫКЛ"</b> уже активен.';
  }

# режим "система ВЫКЛ" не активен

# читаем дату регулятора
my $reg_date = &return_empty_on_error(&ebusctl("read -f $regulator_busname Date"));

# читаем время регулятора
my $reg_time = &return_empty_on_error(&ebusctl("read -f $regulator_busname Time"));

# если ошибка
if ($reg_date eq "" or $reg_time eq "")
  {
	return $return_text;
  }

# убираем возврат строки
$reg_date =~s /\x{0a}//g;
$reg_time =~s /\x{0a}//g;


# проверяем нет ли активных или запланированых режимов "отсутствие"
my $away_mode_active_or_scheduled = &is_away_mode_active_or_scheduled($reg_date, $reg_time);
					
# проверяем запланирован ли режим 	
if ($away_mode_active_or_scheduled eq "yes")
  {
	return 'Выполнение команды невозможно т.к. в регуляторе есть активные или запланированные режимы <b>"отсутствие"</b>.';
  }
elsif ($away_mode_active_or_scheduled eq "")
  {
	return $return_text;
  }

# теперь можно выключать систему
&ebusctl("write $regulator_busname GlobalSystemOff 1");

# после задержки перечитываем режим
sleep (1);

$global_mode = &check_regulator_global_mode; 

if ($global_mode eq "off")
  {
	return ('Успешно активирован режим'."\n".'<b>"система ВЫКЛ".</b>', 'активирован режим <b>"система ВЫКЛ".</b>');
  }

return $return_text;
	
}

# --------------------------------------------------------------------------------

# функция пытается активировать режим "отстутствие". возвращает текст диагностики.
# получает полный текст команды

sub run_bot_cmd_daysaway{

# подключаем модуль проверки дат
use Date::Pcalc qw( Delta_Days Delta_DHMS check_date check_time );

# получаем полный текст команды
my $bot_cmd_text = @_[0];

# инициализируем сообщение об ошибке
my $return_text = 'Произошла внутренняя ошибка при активации режима "отсутствие". Проверьте текущий статус системы.';

# читаем время и дату регулятора
my $reg_date = &return_empty_on_error(&ebusctl("read -f $regulator_busname Date"));
my $reg_time = &return_empty_on_error(&ebusctl("read -f $regulator_busname Time"));

# если ошибка чтения времени и даты
if ($reg_date eq "" or $reg_time eq "")
  {
	return $return_text;
  }

# убираем возврат строки
$reg_date =~s /\x{0a}//g;
$reg_time =~s /\x{0a}//g;

# проверяем включен ли режим "система ВЫКЛ"
my $global_mode = &check_regulator_global_mode; 

# режим "система выкл" включен
if ($global_mode eq "off")
  {
	return 'Выполнение команды невозможно т.к. активен режим <b>"система ВЫКЛ"</b>.';
  }

# ошибка при чтении режима регулятора
if ($global_mode eq "")
  {
	return $return_text;
  }

# можно проверять текст команды

# с помощью регулярного выражения получаем нужные параметры
$bot_cmd_text =~ /^отпуск (\d{1,2}\.\d{1,2}\.\d{4}) (\d{1,2}\:\d{1,2})(?:| температура (\d{1,2}(?:|\.\d{1,2}|,\d{1,2})))$/;

my $mode_end_date = $1;
my $mode_end_time = $2;
my $desired_temp = $3;

# проверяем формат конечной даты
my ($err_msg,$end_day,$end_month,$end_year) = &check_date_format($mode_end_date);

if ($err_msg ne "")
  {
	return "Ошибка: ".$err_msg;
  }

# проверяем формат времени окончания
my ($t_err_msg,$end_hr,$end_min) = &check_time_format($mode_end_time);

if ($t_err_msg ne "")
  {
	return "Ошибка: ".$t_err_msg;
  }

# заменяем в значении температуры запятую на точку (если есть)
$desired_temp =~s /\x{0a}//g;
$desired_temp =~ s/,/\./g;

# проверяем формат температуры
if ($desired_temp ne "" and $desired_temp !~/^\d{1,2}(|\.0|\.5)$/)
  {
	return "Ошибка: неверный формат температуры (укажите либо целое, либо десятичное число в диапазоне 5..30 с шагом 0.5)";
  }

# проверяем значение температуры
if ($desired_temp ne "" and (($desired_temp*1) > 30 or ($desired_temp*1) < 5))
  {
	return "Ошибка: значение температуры вне допустимого диапазона 5..30°C";
  }

# проверяем правильно ли указана конечная дата и время режима

# получаем день месяц год начала режима
my ($start_day,$start_month,$start_year) = split(/\./, $reg_date);

# получаем часы минуты начала режима
my ($start_hr,$start_min,undef) = split(/:/, $reg_time);

# проверяем разницу дней, часов, минут, секнд конца и начала режима (если она равна 0 то режим не работает)
my ($Dd,$Dh,$Dm,$Ds) = Delta_DHMS($start_year,$start_month,$start_day, $start_hr,$start_min,0, $end_year,$end_month,$end_day, $end_hr,$end_min,0);

# проверяем длительность режима (должна быть не нулевая)
if (&check_DHMS_delta_positive($Dd,$Dh,$Dm,$Ds) == 0)
  {
	return 'Ошибка: дата и время окончания режима "отсутсвие" должны быть позже текущих даты и времени регулятора';
  }

# далее активируем для всех настроенных зон режим "отсутсвие"

# счетчик отопительных зон
my $zone_number = 1;

# в цикле формируем html статуса по доступным отопительным зонам 
while ($zone_number <= 9)
  {
	# если зона доступна то читаем ее параметры
	if (&read_regulator_option("z".$zone_number."_present") eq "yes")
	  {
		# выставляем дату начала и конца режима
		&ebusctl("write $regulator_busname z".$zone_number."HolidayEndDate $end_day".".".$end_month.".".$end_year);
		&ebusctl("write $regulator_busname z".$zone_number."HolidayStartDate $start_day".".".$start_month.".".$start_year);

		&ebusctl("write $regulator_busname z".$zone_number."HolidayEndTime $end_hr:$end_min:00");				
		&ebusctl("write $regulator_busname z".$zone_number."HolidayStartTime $start_hr:$start_min:00");

		# если указана температура то записываем ее для текущей зоны
		if ($desired_temp ne "")
		  {
			$desired_temp = $desired_temp*1;
			
			# запись температуры
			&ebusctl("write $regulator_busname z".$zone_number."HolidayTemp ".$desired_temp);
		  } 
		
		sleep (1);

		# проверяем записанную температуру (если была запись)
		if ($desired_temp ne "")
		  {
			# читаем температуру
			my $read_desired_temp = &return_empty_on_error(&ebusctl("read -f $regulator_busname z".$zone_number."HolidayTemp"));

			if ($read_desired_temp eq "" or (($read_desired_temp*1) != ($desired_temp*1)))
			  {
				return $return_text;
		      }
		  }


		# читаем код статуса для зоны
		my $zone_status_number = &get_zone_status_code($zone_number);	

		# ошибка если режим не включился
		if ($zone_status_number eq "" or $zone_status_number ne "7")
		  {
			return $return_text;
		  }
	  }
	# увеличиваем счетчик
	$zone_number += 1;
  }

# если есть приготовление горячей воды
if (&read_regulator_option("hotwater_present") eq "yes")
  {
	# выставляем дату начала и конца режима для приготовления ГВС
	&ebusctl("write $regulator_busname HwcHolidayEndDate $end_day".".".$end_month.".".$end_year);
	&ebusctl("write $regulator_busname HwcHolidayStartDate $start_day".".".$start_month.".".$start_year);

	&ebusctl("write $regulator_busname HwcHolidayEndTime $end_hr:$end_min:00");							
	&ebusctl("write $regulator_busname HwcHolidayStartTime $start_hr:$start_min:00");
	
	sleep (1);
		
	# читаем код статуса для зоны
	my $zone_status_number = &get_zone_status_code("hwc");	
	
	if ($zone_status_number eq "" or $zone_status_number ne "7")
	  {
		return $return_text;
	  }
  }

return ('Успешно активирован режим <b>"отсутствие"</b>'."\n".'(по '.$mode_end_date.', '.$mode_end_time.' включительно).', 'активирован (по '.$mode_end_date.', '.$mode_end_time. ' включительно) режим <b>"отсутствие"</b>.');

}

# --------------------------------------------------------------------------------

# функция пытается выключить глобальный режим "система выкл", а также выключить все активные режимы "отсутствие". 
# возвращает текст диагностики.
# в случае успеха возвращает две текстовых переменных (сообщение для пользователя, уведомление для остальных пользователей)
# никаких параметров не получает

sub run_bot_cmd_offactiveglobalmode{

# инициализируем сообщение об ошибке
my $return_text = 'Произошла внутренняя ошибка при переводе системы в обычный режим работы.';

# флаг совершенных действий
my $actions_performed = 0;

# проверяем включен ли режим "система ВЫКЛ"
my $global_mode = &check_regulator_global_mode; 

# ошибка при чтении режима регулятора
if ($global_mode eq "")
  {
	return $return_text;
  }

# если включен глобальный режим 
if ($global_mode eq "off")
  { 
	# выключаем глобальный режим
	&disable_global_mode($global_mode);

	# выставляем флаг выполнения действия
	$actions_performed = 1;

	# задержка
	sleep (1);
  }

# перечитываем режим
$global_mode = &check_regulator_global_mode;

if ($global_mode ne "none")
  {
	return $return_text;
  }

# далее выключаем активный режим "отсутствие" для отопительных зон и зоны ГВС

# читаем дату регулятора
my $reg_date = &return_empty_on_error(&ebusctl("read -f $regulator_busname Date"));

# если ошибка
if ($reg_date eq "")
  {
	return $return_text;
  }

# убираем возврат строки
$reg_date =~s /\x{0a}//g;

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
			return $return_text;
		  }
		
		# если включен режим отсутствие 
		if ($zone_status_number eq "7") 
		  {
			# выставляем дату начала и конца режима на текущую дату а время на 00:00 (и таким образом выключаем режим)
			&ebusctl("write $regulator_busname z".$zone_number."HolidayEndDate $reg_date");
			&ebusctl("write $regulator_busname z".$zone_number."HolidayStartDate $reg_date");

			&ebusctl("write $regulator_busname z".$zone_number."HolidayEndTime 00:00:00");						
			&ebusctl("write $regulator_busname z".$zone_number."HolidayStartTime 00:00:00");

			# выставляем флаг выполнения действия
			$actions_performed = 1;
			
			sleep (1);

			$zone_status_number = &get_zone_status_code($zone_number);	
			
			if ($zone_status_number eq "" or $zone_status_number eq "7")
			  {
				return $return_text;
			  }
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
		return $return_text;
	  }
	
	# если включен режим отсутствие 
	if ($zone_status_number eq "7") 
	  {
		# выставляем дату начала и конца режима на текущую дату а время на 00:00 (и таким образом выключаем режим)
		&ebusctl("write $regulator_busname HwcHolidayEndDate $reg_date");
		&ebusctl("write $regulator_busname HwcHolidayStartDate $reg_date");

		&ebusctl("write $regulator_busname HwcHolidayEndTime 00:00:00");						
		&ebusctl("write $regulator_busname HwcHolidayStartTime 00:00:00");

		# выставляем флаг выполнения действия
		$actions_performed = 1;
		
		sleep (1);

		$zone_status_number = &get_zone_status_code("hwc");	
		
		if ($zone_status_number eq "" or $zone_status_number eq "7")
		  {
			return $return_text;
		  }
	  }		
  }

# если производились действия
if ($actions_performed)
  {
	return ('Система успешно переведена в обычный режим работы.','система переведена в обычный режим работы.');
  }

return 'Выполнение команды не требуется: система уже работает в обычном режиме.';

}

# --------------------------------------------------------------------------------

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

# если нет ошибки чтения времени и даты
if ($reg_date ne "" and $reg_time ne "")
  {
	# проверяем не включен ли глобальный режим регулятора
	$global_mode = &check_regulator_global_mode; 

	# инициализируем сообщение глобального режима
	my $global_mode_message = ""; # "Система работает в обычном режиме.";

	# если глобальный режим включен
	if ($global_mode eq "off")
	  {
		# выводим соответствующее сообщение о включенном режиме
		$global_mode_message = 'Включен специальный режим работы системы: <i>"'.$zone_sfmode{$global_mode}.'"</i>'."\n\n";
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

# выводим температуру и влажность непосредственно из VRC720
if (&read_regulator_option("show_720_temp_humidity") eq "yes")
  {
	# заголовок 
	$status_text = $status_text."<b>Регулятор VRC720</b>\n";

	# читаем температуру регулятора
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

	# читаем относительную влажность воздуха самого VRC720
	my $regulator_humidity = &return_empty_on_error(&ebusctl("read -f $regulator_busname RoomHumidity"));

	# если нет ошибки то выводим показания
	if ($regulator_humidity eq "")
	  {
		$regulator_humidity = "--";
	  }
	else  
	  {
		# убираем возврат строки
		$regulator_humidity =~s /\x{0a}//g;
	  }

	# добавляем влажность воздуха
	$status_text = $status_text."Относительная влажность воздуха: ".$regulator_humidity."%\n";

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

		# проверяем привязана ли зона
		if (&get_zone_mapping($this_zone_number) =~ /^(1|2|3|4|5)$/)
		  {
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
			my $zone_humidity = &return_empty_on_error(&ebusctl("read -f $regulator_busname z".$this_zone_number."RoomHumidity"));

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
					$mode_end_date_time =" по $day.$month.$year, $hr:$min";
				  }

				# выводим сообщение о включении режима отсутсвие и дате/времени его окончания 
				$status_text = $status_text.'<u>Включен режим</u> <i>"'.$zone_sfmode{"away"}.'"'."</i>$mode_end_date_time\n";
			  }
			elsif ($zone_status_number =~ /^\d{1,2}$/) # режим "отсутствие" не включен 
			  {	
				# читаем спецрежим отопительной зоны и если не включен то читаем обычный режим зоны
				my $this_zone_sfmode = &get_zone_sfmode_number($this_zone_number);

				if ($this_zone_sfmode =~ /^(1|2|3|4|5|6)$/) # спец. режим включен
				  {
					# время окончания режима
					my $mode_end_time = "";
								
					# если режим quick veto то выводим время окончания режима
					if ($this_zone_sfmode eq "3")
					  {
						# читаем время завершения
						my $quick_veto_end_time = &return_empty_on_error(&ebusctl("read -f  $regulator_busname z".$this_zone_number."QuickVetoEndTime"));
				
						# убираем секунды из времени (если присутствуют)
						if ($quick_veto_end_time =~ /^(\d{1,2}):(\d{1,2})/)
						  {
							$mode_end_time =" до <strong>".$1.":".$2."</strong>";
						  }
					  }
			
					$status_text = $status_text."Включен специальный режим: <i>".$zone_sfmode{$this_zone_sfmode}."</i>$mode_end_time\n";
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

				# проверяем запланирован ли режим отсутствие
				
				# читаем данные по режиму 
				my ($mode_scheduled, $mode_start_date, $mode_start_time, $mode_end_date, $mode_end_time) = &check_away_mode_is_scheduled($this_zone_number, $reg_date, $reg_time);

				if ($mode_scheduled eq "yes")
				  {
					# читаем температуру из регулятора (т.к. может быть настроен сдвиг)
					my $desired_temp = &return_empty_on_error(&ebusctl("read -f $regulator_busname z".$this_zone_number."HolidayTemp"));

					# при ошибке выводим прочерки
					if ($desired_temp ne "")
					  {
						# убирем возврат строки
						$desired_temp =~s /\x{0a}//g; 
						
						$desired_temp = " (поддерживаемая темп-ра: ".$desired_temp."°C)";
					  }
					# выводим сообщение о запланированном режиме отсутсвие и дате/времени его начала и окончания и температуре
					$status_text = $status_text.'<u>Запланирован режим</u> <i>"'.$zone_sfmode{"away"}.'"'."</i> с $mode_start_date, $mode_start_time по $mode_end_date, $mode_end_time$desired_temp\n";
				  }
			  }
		  }
		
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
				$mode_end_date_time =" по $day.$month.$year, $hr:$min";
			  }

			# выводим сообщение о включении режима отсутсвие и дате/времени его окончания 
			$status_text = $status_text.'<u>Включен режим</u> <i>"'.$zone_sfmode{"away"}.'"'."</i>$mode_end_date_time\n";
		  }
		elsif ($zone_status_number =~ /^\d{1,2}$/) # режим "отсутствие" не включен 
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
			# проверяем запланирован ли режим отсутсвие для ГВС

			# читаем данные по режиму 
			my ($mode_scheduled, $mode_start_date, $mode_start_time, $mode_end_date, $mode_end_time) = &check_away_mode_is_scheduled("hwc", $reg_date, $reg_time);

			if ($mode_scheduled eq "yes")
			  {
				# выводим сообщение о запланированном режиме отсутсвие и дате/времени его начала и окончания
				$status_text = $status_text.'<u>Запланирован режим</u> <i>"'.$zone_sfmode{"away"}.'"'."</i> с $mode_start_date, $mode_start_time по $mode_end_date, $mode_end_time\n";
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
		$status_text = $status_text."\n<i>Замкнут контакт выключения ГВС</i>\n"; 
	  }
	
	# вставляем пустую стороку
	$status_text = $status_text."\n";
  }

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

$status_text = $status_text."Давление в системе: ".$system_pressure." бар\n";


# статус теплогенератора
my $heater_state = &return_empty_on_error(&ebusctl("read -f $heater_busname Statenumber"));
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
	
	# если артикул опознан
	if ($heater_series_code ne "")
	  {
		# подключаем файл с кодами состояния котла
		eval {require $abs_location."/db/".$heater_series_code."_statuscodes.cgi";};

		if ($status_codes{($heater_state*1)} ne "")
		  {
			# получаем расшифровку кода состояния
			$state_code_description = " - <i>".$status_codes{($heater_state*1)}."</i>";
		  }		
	  }

	$heater_state = "S.".$heater_state.$state_code_description;
  }

$status_text = $status_text."Состояние теплогенератора: ".$heater_state."\n\n";

# счетчик отопительных контуров
my $hc_number = 1;

# счетчик показанных контуров
my $hc_counter = 0;

# в цикле читаем температуру отопительных контуров 
while ($hc_number <= 9)
  {
	# если контур включен то генерируем html  с ее статусом
	if (&read_regulator_option("hc".$hc_number."_present") eq "yes")
	  {
		if($hc_counter < 1 or $eval_limitation == 0)
		  {
			# получаем температуру контура
			my $flow_temp = &return_empty_on_error(&ebusctl("read -f $regulator_busname Hc".$hc_number."FlowTemp"));
			
			if ($flow_temp eq "")
			  {
				$flow_temp = "--";
			  }
			else
			  {
				# убираем возврат строки 
				$flow_temp =~s /\x{0a}//g;
				
				# форматируем вывод температуры
				$flow_temp = &format_temperature($flow_temp);
			  }

			# добавляем температуру контуров
			$status_text = $status_text."Температура контура ".$hc_number.": ".$flow_temp."°C\n";
		  }

		# увеличиваем счетчик
		$hc_counter += 1;
	  }
	# увеличиваем счетчик
	$hc_number += 1;
  }

return $status_text;

}

# --------------------------------------------------------------------------------

# функция возвращает значение указывающее к какому регулятору (прибору управления) привязана зона
# если зона не привязана, то чтение комнатной температуры невозможно
# 0=none; 1=VRC7XX 2=VR9X.1 3=VR9X.2 4=VR9X.3
# получает номер зоны, в случае ошибки возвращает ""

sub get_zone_mapping {

# чтение входных параметров
my $this_zone_type = @_[0];

my $regulator_zone_name = "";

# в зависимости от типа зоны читаем разные переменные регулятора
if ($this_zone_type =~/^\d{1}$/)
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
if ($this_zone_type =~/^\d{1}$/)
  {
	$regulator_zone_name = "z".$this_zone_type."OpModeHeating";
  }
elsif ($this_zone_type eq "hwc")
  {
	$regulator_zone_name = "HwcOpMode";
  }
else
  {
	return ("");
  }

# читаем режим
my $zone_mode = &ebusctl("read -f $regulator_busname -n ".$regulator_zone_name);

# если ошибка то пусто
$zone_mode = &return_empty_on_error($zone_mode);

# убираем возврат строки
$zone_mode =~s /\x{0a}//g;

return $zone_mode;

}

# --------------------------------------------------------------------------------

# функция проверяет находится ли зона внутри активного временного окна
# получает номер зоны или hwc (для горячей воды), текущую дату и время
# возвращает 1 если зона внутри окна и 0 если вне окна 
# если ошибка - возвращает 2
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
	return 2,"";
  }

# читаем временные окна для текущей зоны и дня недели  
my @complete_time_windows_data = &get_time_windows_data ($this_zone_type, $dow);

# если ошибка при чтении временных окон то выходим
if ($complete_time_windows_data[0] eq "") 
  {
	return 2,""; # код 2 = это ошибка
  }

# если временных окон нет
if ($complete_time_windows_data[0] eq "notimeslots") 
  {
	# нет активных окон (неактивная временная зона до конца дня
	return 0,"24:00";
  }

# получены корректные данные

# определяем количество временных окон 
my $time_slots_cnt  = @complete_time_windows_data;

# инициализируем массив с временем начала и конца временных окон (всегда четное кол-во элементов массива)
my @time_windows_data = ();

# инициализируем счетчик
my $tmp_slot_cnt = 0;

# создаем новый массив где элементы = время начала и конца каждого временного окна
while ($tmp_slot_cnt < $time_slots_cnt)
	 {
		# заносим в новый массив время начала и конца временого окна, третий параметр (если есть) отбрасываем
		($time_windows_data[($tmp_slot_cnt*2)], $time_windows_data[($tmp_slot_cnt*2 + 1)], undef) = split(/;/, $complete_time_windows_data[$tmp_slot_cnt]);
		
		# увеличиваем счетчик
		$tmp_slot_cnt += 1;
	 }

# переводим текущее время регулятора в секунды
my ($hr,$min,$sec) = split(/:/, $this_time);
my $current_sec = ($hr*3600)+($min*60)+($sec*1);

# счетчик позиции
my $timeslot_pos = 0;

# инициализируем хэш где ключи - значения начала каждого временного окна в секундах, а данные - время чч:мин
my %window_start_time_in_sec = ();

# цикл по парам значений временного окна (инкримент на 2 позиции, макс позиция считается по количеству временных окон)
while ($timeslot_pos <= (($time_slots_cnt*2)-2))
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
		$window_start_time_in_sec{($window_start_sec*1)} = $time_windows_data[$timeslot_pos];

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

# неактивная зона до конца дня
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
my $desired_temp = &ebusctl("read -f $regulator_busname z".$this_zone_number."ActualHeatingRoomTempDesired");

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
if ($result =~/^\d+$/)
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
	
	# если артикул опознан
	if ($heater_series_code ne "")
	  {
		# подключаем файл с кодами состояния котла
		eval {require $abs_location."/db/".$heater_series_code."_statuscodes.cgi";};

		if ($status_codes{($heater_state*1)} ne "")
		  {
			# получаем расшифровку кода состояния
			$state_code_description = " - <i>".$status_codes{($heater_state*1)}."</i>";
		  }		
	  }

	$heater_state = "S.".$heater_state.$state_code_description;
  }

$parameters_text = $parameters_text."Состояние теплогенератора: ".$heater_state."\n\n";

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

			my $hc_mixer_status_value = &return_empty_on_error(&ebusctl("read -f $regulator_busname -n Hc".$this_hc_number."MixerPosition"));
			$hc_mixer_status_value =~s /\x{0a}//g;
			if ($hc_mixer_status_value ne "") {$hc_mixer_status = $hc_mixer_status_value."%";}

			# добавляем состояние смесителя
			$parameters_text = $parameters_text."Смеситель: ".$hc_mixer_status."\n\n";
		  }

		# увеличиваем счетчик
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
if ($port_number !~/^\d{1,2}$/)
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
$func_html = join("",&ssi_include($page_templates_dir."ctlv2_ext_contact_action_disable_HWC.html")); 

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

# получаем текущее состояние ГВС и можно ли его изменить
my ($hwc_on, $hwc_changable) = &read_hwc_status;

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

# проверяем не включен ли один из глобальных режимов регулятора
my $global_mode = &check_regulator_global_mode; 

if ($global_mode eq "") # ошибка чтения глобального режима
  {
	return "","";
  }
elsif ($global_mode eq "off") # регулятор в режиме "система выкл"
  {
	return "0","0";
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

# функция возвращает время и дату начала или завершения режима "отсутствие"
# получает либо номер зоны, либо hwc для горячей воды и атрибут даты, которую необходимо получить: начало или конец режима (begin|end) 
# в случае ошибки возвращает массив из пяти пустых значений

sub get_away_mode_date_time {

# чтение входных параметров
my $this_zone_type = @_[0];
my $this_date_attribute = @_[1];

my $start_end = "";

if ($this_date_attribute eq "begin")
  {
	$start_end = "Start";
  }
elsif ($this_date_attribute eq "end")
  {
	$start_end = "End";
  }
else
  {
	return ("","","","","");
  }

# имя зоны для запроса
my $regulator_zone_name = "";

# в зависимости от типа зоны читаем разные переменные регулятора
if ($this_zone_type =~/^\d{1}$/)
  {
	$regulator_zone_name = "z".$this_zone_type;
  }
elsif ($this_zone_type eq "hwc")
  {
	$regulator_zone_name = "Hwc";
  }
else
  {
	return ("","","","","");
  }

my $hr = "";
my $min = "";

# читаем время
my $start_end_time = &return_empty_on_error(&ebusctl("read -f $regulator_busname ".$regulator_zone_name."Holiday".$start_end."Time"));

# убираем секунды из времени (если присутствуют)
if ($start_end_time =~ /^(\d{1,2}):(\d{1,2})/)
  {
	$hr = $1;
	$min = $2;
  }
else # ошибка чтения
  {
	return ("","","","","");
  }

# читаем дату
my $start_end_date = &return_empty_on_error(&ebusctl("read -f $regulator_busname ".$regulator_zone_name."Holiday".$start_end."Date"));

# убираем возврат строки
$start_end_date =~s /\x{0a}//g;

# получаем дд.мм.гг
if ($start_end_date =~ /^(\d{1,2})\.(\d{1,2})\.(\d{4})$/)
  {
	return ($hr,$min,$1,$2,$3);
  }

return ("","","","","");

}

# --------------------------------------------------------------------------------

# функция проверяет запланирован ли режим "отсутствие" для данной зоны
# получает номер отопительной зоны или "hwc" для ГВС  
# возвращает "yes" + даты/время начала и конца если заланирован и "no" если не запланирован и пусто если ошибка

sub check_away_mode_is_scheduled {

# чтение входных параметров
my $this_zone_type = @_[0];
my $this_reg_date  = @_[1];
my $this_reg_time  = @_[2];

# получаем дату и время начала режима "отсутствие"
my ($mode_start_hr,$mode_start_min,$mode_start_day,$mode_start_month,$mode_start_year) = &get_away_mode_date_time($this_zone_type, "begin");

# получаем дату и время окончания режима "отсутствие"
my ($mode_end_hr,$mode_end_min,$mode_end_day,$mode_end_month,$mode_end_year) = &get_away_mode_date_time($this_zone_type, "end");

# проверяем запланирован ли режим
my $scheduled_result = &check_mode_scheduled("$mode_start_day.$mode_start_month.$mode_start_year","$mode_start_hr:$mode_start_min:00","$mode_end_day.$mode_end_month.$mode_end_year","$mode_end_hr:$mode_end_min:00", $this_reg_date, $this_reg_time);

# если режим запланирован
if ($scheduled_result eq "yes")  
  {
	return ("yes", "$mode_start_day.$mode_start_month.$mode_start_year","$mode_start_hr:$mode_start_min","$mode_end_day.$mode_end_month.$mode_end_year","$mode_end_hr:$mode_end_min");
  }                                                                                                                                                                                                                   
elsif ($scheduled_result eq "no")
  {
	return "no";
  }

return "";

}

# --------------------------------------------------------------------------------

# функция проверяет есть ли хотя бы один активный или запланированный режим "отсуствие" 
# если хотя бы для одной зоны режим "отсутствие" активен или запланирован - возвращает "yes" 
# если нет активных или запланированных режимов возвращает "no"
# в случае ошибки возвращает пусто ""

sub is_away_mode_active_or_scheduled {

# читаем входные параметры
my $reg_date = @_[0];
my $reg_time = @_[1];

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
			return "";
		  }
		
		# если включен режим отсутствие 
		if ($zone_status_number eq "7") 
		  {
			return "yes";
		  }				
		else # проверяем запланирован ли режим "отсутствие"
		  {
			# читаем данные по режиму 
			my ($mode_scheduled, undef, undef, undef, undef) = &check_away_mode_is_scheduled($zone_number, $reg_date, $reg_time);

			if ($mode_scheduled eq "") # ошибка чтения
			  {
				return "";
			  }
			elsif ($mode_scheduled eq "yes")
			  {
				return "yes";
			  }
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
		return "";
	  }
	elsif ($zone_status_number eq "7") # включен режим отсутствие 
	  {
		return "yes";
	  }				
	else # проверяем запланирован ли режим "отсутствие"
	  {
		# читаем данные по режиму 
		my ($mode_scheduled, undef, undef, undef, undef) = &check_away_mode_is_scheduled("hwc", $reg_date, $reg_time);

		if ($mode_scheduled eq "") # ошибка чтения
		  {
			return "";
		  }
		elsif ($mode_scheduled eq "yes")
		  {
			return "yes";
		  }
	  } 
  }		

return "no"; 

}

# --------------------------------------------------------------------------------

# функция получает разницу в днях, часах, минутах, секундах
# возвращает 1 если она положительная и 0 если разницы нет или она отрицательная 

sub check_DHMS_delta_positive {

# чтение входных параметров
my $Dd = @_[0];
my $Dh = @_[1];
my $Dm = @_[2];
my $Ds = @_[3];

# если есть положительная разница хотя бы в одном параметре то режим активен
if ($Dd > 0)
  {
	return 1;
  }
elsif($Dd == 0)
  {
	if ($Dh > 0)
	  {
		return 1;
	  }
	elsif($Dh == 0)
	  {
		if ($Dm > 0)
		  {
			return 1;
		  }
		elsif($Dm == 0 and $Ds > 0 )
		  {
			return 1;
		  }
	  }	  
   }

return 0;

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
