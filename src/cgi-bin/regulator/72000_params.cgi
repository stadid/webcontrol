# файл содержащий код для управления регулятором серии VRC720
# страница [параметры]

# поверяем не находимся ли мы в ознакомительном режиме
&check_eval_limitations;

# читаем время и дату регулятора
local $reg_date = &ebusctl("read -f $regulator_busname Date");
$reg_date = &return_empty_on_error($reg_date); 

# читаем время регулятора
local $reg_time = &ebusctl("read -f $regulator_busname Time");
$reg_time = &return_empty_on_error($reg_time); 

#### действий нет - показываем основной html ####
 
# инициализируем сообщение об ошибке
local $regulator_date_time = "ошибка чтения";

# если нет ошибки чтения времени и даты
if ($reg_date ne "" and $reg_time ne "")
  {
	$regulator_date_time = $reg_time."&nbsp;".$reg_date;
  }

# давление в системе
local $system_pressure = &return_empty_on_error(&ebusctl("read -f $regulator_busname WaterPressure"));

if ($system_pressure eq "")
  {
	$system_pressure = "--";
  }
else
  {
	$system_pressure = &narodmon_prc_function_1($system_pressure);
  }

# статус котла
local $heater_state = &return_empty_on_error(&ebusctl("read -f -n $heater_busname Statenumber"));

$heater_state  =~s /\x{0a}//g;

local $state_code_description = "Теплогенератор 1\\nрасшифровка кода состояния отсутствует";

if ($heater_state eq "")
  {
	$heater_state = "--";
  }
else
  {
	# получаем код семейства
	my $heater_series_code = &read_regulator_option("heaterseriescode");
	
	# получаем расшифровку кода состояния
	my $status_code_text_description = &get_heater_status_description_by_family_statuscode($heater_series_code, $heater_state);
	
	# если есть расшифровка кода состояния	
	if ($status_code_text_description ne "")
	  {
		# получаем код состояния
		$state_code_description = "Состояние теплогенератора 1\\nКод: S.".$heater_state."\\n".$status_code_text_description;
	  }		
  }


# температура подачи теплогенератора
local $forward_line_temp = &prepare_heater_forward_return_temp(&return_empty_on_error(&ebusctl("read -f -n $heater_busname FlowTemp")));

# температура обратки теплогенератора
local $return_line_temp = &prepare_heater_forward_return_temp(&return_empty_on_error(&ebusctl("read -f -n $heater_busname ReturnTemp")));


# выводим в цикле состояние всех отопительных контуров
local $hc_status_html = "";

# если не в ознакомительном режиме то перед отопительными контурами выводим состояние теплогенераторов в каскаде
if ($eval_limitation == 0)
  {
	$hc_status_html = $hc_status_html.&generate_cascade_heaters_status_html;
  }

# счетчик отопительных зон
my $hc_number = 1;

# счетчие контуров
my $hc_counter = 0;

# в цикле формируем html статуса по доступным отопительным зонам 
while ($hc_number <= 9)
  {
	# если контур включен то генерируем html  с ее статусом
	if (&read_regulator_option("hc".$hc_number."_present") eq "yes")
	  {
		if($hc_counter < 1 or $eval_limitation == 0)
		  {
			my $full_params = 0;
			
			if ($query->url_param("hc".$hc_number) eq "yes")
			  {
				$full_params = 1;
			  }

			# добавляем статус контуров
			$hc_status_html = $hc_status_html.&generate_hc_status_html($hc_number,$full_params);
		  }		 

		# увеличиваем счетчик
		$hc_counter += 1;
	 }
	# увеличиваем счетчик
	$hc_number += 1;
  }

# если мы в ознакомительном режиме и включено больше одного контура
if ($eval_limitation and $hc_counter > 1)
  {
	$hc_status_html = $hc_status_html."<center><p class='errtext'><img src ='/i/preview.svg' width='46' height='46'><br>количество отображаемых контуров<br>ограничено в ознакомительной версии</p></center><hr style='margin-bottom: 2rem; margin-top:2rem'>";
  }


# добавляем вывод пользовательских параметров, если настроены
local $userparams_html = &generate_userparams_html;

# инициализируем html состояния входов управления
local $inputs_status_html = "";

# читаем номер порта gpio адаптера (если есть - то управление при помощи внешнего контакта включено)
my $usb_gpio_extender_port_number = &read_notifications_option("usb_gpio_extender_port_number");

# если есть номер порта то выводим состояния входов
if ($usb_gpio_extender_port_number =~/^\d{1,2}$/)
  {
	$inputs_status_html = &generate_gpio_inputs_state_html ($usb_gpio_extender_port_number,"params_extcontact_status.html","show_active_enabled_actions");
  }

# выводим html страницы параметров
$action_output = join("",&ssi_include($page_templates_dir."ctlv2_params_page.html"));
 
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

# функция создает html статуса нагревательного контура 
# получает номер контура, и флаг вывода всех параметров (по умолчанию выводит только основные параметры) в случае ошибки заполняет шаблон плейсхолдерами  

sub generate_hc_status_html {

# чтение входных параметров
local $this_hc_number = @_[0];
my $show_all_params   = @_[1];

if ($this_hc_number !~/^\d{1}$/)
  {
	return "";
  }

# далее читаем основные параметры

# текущая температура контура
local $flow_temp = &return_empty_on_error(&ebusctl("read -f $regulator_busname Hc".$this_hc_number."FlowTemp"));
if ($flow_temp eq "") {$flow_temp = "--";} else {$flow_temp = &format_temperature($flow_temp);}

# желаемая температура контура
local $flow_temp_desired = &return_empty_on_error(&ebusctl("read -f $regulator_busname Hc".$this_hc_number."ActualFlowTempDesired"));
if ($flow_temp_desired eq "") {$flow_temp_desired = "--";} else {$flow_temp_desired = &format_temperature($flow_temp_desired);}

# статус контура
local $hc_status = "ошибка чтения";
my $hc_status_code = &return_empty_on_error(&ebusctl("read -f $regulator_busname -n Hc".$this_hc_number."Status"));
$hc_status_code =~s /\x{0a}//g;
if ($hc_status_code ne "0" and $hc_status_code ne "") {$hc_status = "активен";} 
elsif ($hc_status_code eq "0") {$hc_status = "неактивен";}

# тип контура
local $hc_type_name = "";
my $hc_type_code = &return_empty_on_error(&ebusctl("read -f $regulator_busname -n Hc".$this_hc_number."CircuitType"));
$hc_type_code =~s /\x{0a}//g;
if ($hc_type_code =~/^(0|1|2|3|4|5|6)$/) {$hc_type_name = "тип: ".$hc_type{$hc_type_code};} 

# статус насоса
local $hc_pump_status = "---";
my $hc_pump_status_code = &return_empty_on_error(&ebusctl("read -f $regulator_busname -n Hc".$this_hc_number."PumpStatus"));
$hc_pump_status_code =~s /\x{0a}//g;
if ($hc_pump_status_code eq "1") {$hc_pump_status = "ВКЛ";} 
elsif ($hc_pump_status_code eq "0") {$hc_pump_status = "ВЫКЛ";}


# статус смесителя
local $hc_mixer_status = "---";
my $hc_mixer_status_value = &return_empty_on_error(&ebusctl("read -f $regulator_busname -n Hc".$this_hc_number."MixerPosition"));
$hc_mixer_status_value =~s /\x{0a}//g;
if ($hc_mixer_status_value ne "")
  {
	$hc_mixer_status = "&nbsp;".$hc_mixer_status_value."%";
  }

# ссылка на показ всех параметров контура
local $other_hc_params_html = "<center><a href='/cgi-bin/webcontrol.cgi?exec=params&hc$this_hc_number=yes&rnd=$rnd' $link_pageloader_js>показать параметры контура</a></center>";

# проверяем нужно ли показывать все параметры контура
if ($show_all_params == 1)
  {
	# получаем доп параметры

	# инициализируем html парамтеров контура
	local $hc_params_list_html="";

	# в зависимости от типа контура будет разный набор парметров (в условиях перечисляются коды типов контуров)
	# 0=inactive;1=mixer;2=fixed;3=hwc;4=returnincr;5=pool;6=circulation,
	
	
	if ($hc_type_code =~/^(1)$/)
	  {
		# название параметра
		local $param_name="Мин. допустимая температура контура:";
		
		# минимальная температура контура
		local $param_value = &read_simple_hc_param_value($this_hc_number,"MinHeatingFlowTempDesired");
		
		# выводим ссылку на редактирование переметра
		$param_value = &generate_param_edit_link("Hc".$this_hc_number."MinHeatingFlowTempDesired",$param_value);
		
		# добавляем единицы измерения
		$param_value = $param_value."<sup>o</sup>C";

		# добавляем строку в список параметров
		$hc_params_list_html = $hc_params_list_html.join("",&ssi_include($page_templates_dir."ctlv2_params_hc_extra_status_string.html")); 
	  }

	
	if ($hc_type_code =~/^(1)$/)
	  {
		# название параметра
		local $param_name="Макс. допустимая температура контура:";

		# максимальная температура контура
		local $param_value = &read_simple_hc_param_value($this_hc_number,"MaxHeatingFlowTempDesired");
				
		# выводим ссылку на редактирование переметра
		$param_value = &generate_param_edit_link("Hc".$this_hc_number."MaxHeatingFlowTempDesired",$param_value);
		
		# добавляем единицы измерения
		$param_value = $param_value."<sup>o</sup>C";

		# добавляем строку в список параметров
		$hc_params_list_html = $hc_params_list_html.join("",&ssi_include($page_templates_dir."ctlv2_params_hc_extra_status_string.html")); 
	  }


	if ($hc_type_code =~/^(1)$/)
	  {
		# название параметра
		local $param_name="Режим регулировки по т-ре помещения:";

		# режим регулировки по температуре помещения
		local $param_value = "";

		my $hc_room_regulation_type_code = &return_empty_on_error(&ebusctl("read -f $regulator_busname -n Hc".$this_hc_number."RoomTempMod"));
		$hc_room_regulation_type_code =~s /\x{0a}//g;
		if ($hc_room_regulation_type_code eq "0") {$param_value = "Неакт.";} 
		elsif ($hc_room_regulation_type_code eq "1") {$param_value = "Актив.";}
		elsif ($hc_room_regulation_type_code eq "2") {$param_value = "Расширенн.";}

		# выводим ссылку на редактирование переметра
		$param_value = &generate_param_edit_link("Hc".$this_hc_number."RoomTempMod",$param_value);
				
		# добавляем строку в список параметров
		$hc_params_list_html = $hc_params_list_html.join("",&ssi_include($page_templates_dir."ctlv2_params_hc_extra_status_string.html")); 
	  }


	if ($hc_type_code =~/^(1)$/)
	  {
		# название параметра
		local $param_name="Ночной режим:";

		# режим авто отключения
		local $param_value = "";
		my $hc_autooff_code = &return_empty_on_error(&ebusctl("read -f $regulator_busname -n Hc".$this_hc_number."SetBackMode"));
		$hc_autooff_code =~s /\x{0a}//g;
		if ($hc_autooff_code eq "0") {$param_value = "Эконом";} 
		elsif ($hc_autooff_code eq "1") {$param_value = 'Норм.';}

		# выводим ссылку на редактирование переметра
		$param_value = &generate_param_edit_link("Hc".$this_hc_number."SetBackMode",$param_value);

		# добавляем строку в список параметров
		$hc_params_list_html = $hc_params_list_html.join("",&ssi_include($page_templates_dir."ctlv2_params_hc_extra_status_string.html")); 
	  }


	if ($hc_type_code =~/^(1|2|5)$/)
	  {
		# название параметра
		local $param_name="Отключение контура по наружной т-ре:";

		# граница отключения по НТ
		local $param_value = &read_simple_hc_param_value($this_hc_number,"SummerTempLimit");
		
		# выводим ссылку на редактирование переметра
		$param_value = &generate_param_edit_link("Hc".$this_hc_number."SummerTempLimit",$param_value);

		# добавляем единицы измерения
		$param_value = "+".$param_value."<sup>o</sup>C";

		# добавляем строку в список параметров
		$hc_params_list_html = $hc_params_list_html.join("",&ssi_include($page_templates_dir."ctlv2_params_hc_extra_status_string.html")); 
	  }


	if ($hc_type_code =~/^(1)$/)
	  {
		# название параметра
		local $param_name="Отопительная кривая:";

		# отопительная кривая
		local $param_value = &read_simple_hc_param_value($this_hc_number,"HeatCurve");

		# выводим ссылку на редактирование переметра
		$param_value = &generate_param_edit_link("Hc".$this_hc_number."HeatCurve",$param_value);
		
		# добавляем строку в список параметров
		$hc_params_list_html = $hc_params_list_html.join("",&ssi_include($page_templates_dir."ctlv2_params_hc_extra_status_string.html")); 
	  }


	if ($hc_type_code =~/^(1)$/)
	  {
		# название параметра
		local $param_name="Адаптация отопительной кривой:";

		# адаптация отопительной кривой
		local $param_value = &read_simple_hc_param_value($this_hc_number,"HeatCurveAdaption");
		
		# выводим ссылку на редактирование переметра
		$param_value = &generate_param_edit_link("Hc".$this_hc_number."HeatCurveAdaption",$param_value);
		
		# добавляем строку в список параметров
		$hc_params_list_html = $hc_params_list_html.join("",&ssi_include($page_templates_dir."ctlv2_params_hc_extra_status_string.html")); 
	  }
		

	if ($hc_type_code =~/^(2)$/)
	  {
		# название параметра
		local $param_name="Расч.темп.под.лин.желаемая:";

		# температура подачи день
		local $param_value = &read_simple_hc_param_value($this_hc_number,"DesiredTemp");
		
		# выводим ссылку на редактирование переметра
		$param_value = &generate_param_edit_link("Hc".$this_hc_number."DesiredTemp",$param_value);
		
		# добавляем единицы измерения
		$param_value = $param_value."<sup>o</sup>C";

		# добавляем строку в список параметров
		$hc_params_list_html = $hc_params_list_html.join("",&ssi_include($page_templates_dir."ctlv2_params_hc_extra_status_string.html")); 
	  }


	if ($hc_type_code =~/^(2)$/)
	  {
		# название параметра
		local $param_name="Расч.темп.под.лин.ночь:";

		# температура подачи ночь
		local $param_value = &read_simple_hc_param_value($this_hc_number,"DesiredSetbackTemp");
		
		# выводим ссылку на редактирование переметра
		$param_value = &generate_param_edit_link("Hc".$this_hc_number."DesiredSetbackTemp",$param_value);
		
		# добавляем единицы измерения
		$param_value = $param_value."<sup>o</sup>C";

		# добавляем строку в список параметров
		$hc_params_list_html = $hc_params_list_html.join("",&ssi_include($page_templates_dir."ctlv2_params_hc_extra_status_string.html")); 
	  }

		
	if ($hc_type_code =~/^(4)$/)
	  {
		# название параметра
		local $param_name="Заданная т-ра обратной линии:";

		# температура обратки
		local $param_value = &read_simple_hc_param_value($this_hc_number,"DesiredReturnTemp");

		# выводим ссылку на редактирование переметра
		$param_value = &generate_param_edit_link("Hc".$this_hc_number."DesiredReturnTemp",$param_value);
		
		# добавляем единицы измерения
		$param_value = $param_value."<sup>o</sup>C";

		# добавляем строку в список параметров
		$hc_params_list_html = $hc_params_list_html.join("",&ssi_include($page_templates_dir."ctlv2_params_hc_extra_status_string.html")); 
	  }


	if ($hc_type_code =~/^(1|2|5)$/)
	  {
		# название параметра
		local $param_name="Повышение расчетной т-ры контура:";

		# коррекция желаемой температуры вверх
		local $param_value = &return_empty_on_error(&ebusctl("read -f $regulator_busname Hc".$this_hc_number."ExcessTemp"));
		$param_value =~s /\x{0a}//g;
		if ($param_value eq "") {$param_value = "--";} 
		
		# выводим ссылку на редактирование переметра
		$param_value = &generate_param_edit_link("Hc".$this_hc_number."ExcessTemp",$param_value);
		
		# добавляем единицы измерения
		$param_value = $param_value." K";

		# добавляем строку в список параметров
		$hc_params_list_html = $hc_params_list_html.join("",&ssi_include($page_templates_dir."ctlv2_params_hc_extra_status_string.html")); 
	  }


	if ($hc_type_code =~/^(3)$/)
	  {
		# название параметра
		local $param_name="Желаемая темп-ра горячей воды:";
		
		# желаемая температура горячей воды
		local $param_value = &return_empty_on_error(&ebusctl("read -f $regulator_busname HwcTempDesired"));
		$param_value =~s /\x{0a}//g;
		if ($param_value eq "") {$param_value = "--";} 
		
		# выводим ссылку на редактирование переметра
		$param_value = &generate_param_edit_link("HwcTempDesired",$param_value);
				
		# добавляем единицы измерения
		$param_value = $param_value."<sup>o</sup>C";

		# добавляем строку в список параметров
		$hc_params_list_html = $hc_params_list_html.join("",&ssi_include($page_templates_dir."ctlv2_params_hc_extra_status_string.html")); 

		# название параметра
		$param_name="Факт. темпер. накопителя:";
		
		# фактическая температура накопителя горячей воды
		$param_value = &return_empty_on_error(&ebusctl("read -f $regulator_busname HwcStorageTemp"));
		$param_value =~s /\x{0a}//g;
		if ($param_value eq "") {$param_value = "--";} 
		
		# выводим ссылку на редактирование переметра
		$param_value = &generate_param_edit_link("HwcStorageTemp",$param_value);
		
		# добавляем единицы измерения
		$param_value = $param_value."<sup>o</sup>C";

		# добавляем строку в список параметров
		$hc_params_list_html = $hc_params_list_html.join("",&ssi_include($page_templates_dir."ctlv2_params_hc_extra_status_string.html")); 
	  }


	# формируем html дополнительных параметров
	$other_hc_params_html = join("",&ssi_include($page_templates_dir."ctlv2_params_hc_extra_status.html")); 
  }


# возвращаем сформированный html контура  
my $this_hc_html = join("",&ssi_include($page_templates_dir."ctlv2_params_hc_status.html"));   
 
return $this_hc_html;

}

# --------------------------------------------------------------------------------

# функция формирует HTML c пользовательскими параметрами
# в случае ошибки возвращает пусто

sub generate_userparams_html {

use Encode;

# подключаем хэш с переводами параметров
eval {require "./db/720_default_ebusd_paramnames_db.cgi";};

# читаем circuitname теплогенератора
my $heater_circuitname = &read_regulator_option("heatercircuitname");

# доступ к настройке только если регулятор опознан
my $regulator_circuitname = &read_regulator_option("circuitname");


my $strings_html = "";
my $this_sql_error = 0;

# флаг наличия пользовательских параметров
my $params_present = 0;

my $sth = $dbh->prepare("SELECT paramid, position, paramname, circuitname, translation FROM userparams ORDER BY position") or $this_sql_error=1;
$sth->execute() or $this_sql_error=1;

my $max_position = 0;

if ($this_sql_error == 0)
  {
    while(my @row = $sth->fetchrow_array())
	    {
			# выставляем флаг наличия параметров
			$params_present = 1;

			# получаем данные из БД
			local $this_paramid =$row[0];
			local $this_position = $row[1];
			local $this_paramname = $row[2];
			   my $this_circuitname = $row[3];
			local $this_translation = $row[4];

			# запоминаем позицию параметра
			$max_position = $this_position;

			if ($this_position < 2 or $eval_limitation == 0)
		      {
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

				# получаем из ebusd значение и тип параметра чтобы автоматом вывести единицы измерения
				local $param_value="";
				
				# обрабатываем единственный случай когда вместо одного значения читается список ошибок
				if ($this_paramname eq "errorhistory")
				  {
					my $cnt = 0; 
					while ($cnt < 10)
					  {
						# сначала значение
						my $this_param_value = &return_empty_on_error(&ebusctl("read -f -i $cnt -c $this_circuitname ".$this_paramname));
						
						# убираем возврат строки 
						$this_param_value =~s /\x{0a}//g;
						
						# если ошибка то добавляем ее в список
						if ($this_param_value ne "")
						  {
							# если список ошибок выводится для теплогенератора то доступна их расшифровка
							if ($this_circuitname eq $heater_circuitname and $this_param_value =~/^1;.+;([0-9]+)$/)
							  {
								# получаем код семейства
								my $heater_series_code = &read_regulator_option("heaterseriescode");
								
								# получаем расшифровку кода ошибки
								my $error_code_description = &get_heater_error_description_by_family_errcode($heater_series_code, $1);
																
								# если есть расшифровка
								if ($error_code_description ne "")
								  {									  
									# преобразуем номер ошибки в ссылку на описание
									my $subst = '<a href="'."javascript:alert('F.$1\\n$error_code_description');".'">'.$1."</a>";
								
									$this_param_value =~s /[0-9]+$/$subst/g;									 		
								  }
							  }
							
							my $br="";
							if ($param_value ne "") {$br = "<br>";}
							$param_value = $param_value.$br.$this_param_value;
						  }
						# увеличиваем счетчик ошибок
						$cnt +=1; 
					  }
				  }
				else
				  {
					# сначала значение
					$param_value = &return_empty_on_error(&ebusctl("read -f -c $this_circuitname ".$this_paramname));
				   }

				# если пусто то заменяем плейсхолдером
				if ($param_value eq "")
				  {
					$param_value = "--";
				  }

				# затем тип параметра
				my @param_details = split(/,/,(&return_empty_on_error(&ebusctl("find -f -e -c $this_circuitname ".$this_paramname))));
				
				# извлекаем комментарий и тип параметра
				my $ebusd_comment = $param_details[3];
				my $param_type = $param_details[14];
				
				# выводим единицу измерения параметра в заисимости от его типа
				$param_value = $param_value." ".$param_unit{$param_type};
				
				# если перевод праметра не задан то выводим комментарий ebusd	
				local $this_comment = "";
				
				if ($this_translation eq "" and $ebusd_comment ne "")
				  {
					# заменяем символы, которые могут повредить вывод
					$ebusd_comment =~ s/</&lt;/g;
					$ebusd_comment =~ s/>/&gt;/g;
					
					$this_comment = "<br><small>".$ebusd_comment."</small>";
				  }

				# если  расшифровки параметра нет то выводим его обозначение в ebusd 
				if ($this_translation eq "")
				  {
					$this_translation = $this_paramname;
				  }
			
				# выводим иконку либо регулятора, либо котла в зависимости от типа устройства
				local $device_image = "<img src='/i/placeholder.svg' width='40' height='40'>";

				if ($this_circuitname eq $regulator_circuitname)
				  {
					$device_image = "<img src='/i/sfmode.svg' width='40' height='40'>";
				  }
				elsif ($this_circuitname eq $heater_circuitname)
				  {
					$device_image = "<img src='/i/heater_thin.svg' width='30' height='30'>";
				  }
				
				
				# добавляем параметр       
				$strings_html=$strings_html.join("",&ssi_include($page_templates_dir."status_userparam_template.html"));
			 }		  
		}
    
	$sth->finish();
  }

# если параметры есть то добавляем заголовок
if ($params_present == 1)
  {
	$strings_html = "<center><h4 style='margin-bottom:0rem;'>Пользовательские параметры</h4><img src='/i/settings.svg' style='vertical-align:middle' height='20' width='20'>&nbsp;&nbsp;<a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=userparamscfg&rnd=$rnd'>настроить отображение</a></center><hr style='margin-bottom: 1.0rem; margin-top:2.5rem'>".$strings_html;
  }

# если мы в озакомительной версии и параметров больше одного то выводим сообщение об ограничении 
if ($max_position > 1 and $eval_limitation == 1)
  {
	$strings_html = $strings_html."<center><p class='errtext'><img src ='/i/preview.svg' width='46' height='46'><br>количество отображаемых параметров<br>ограничено в ознакомительной версии</p></center><hr style='margin-bottom: 2rem; margin-top:2rem'>";
  }

return $strings_html;

}
 
# --------------------------------------------------------------------------------

# функция читает значение параметра нагревательного контура 
# получает номер контура, и название параметра, в случае ошибки возвращает "--" 

sub read_simple_hc_param_value {

# чтение входных параметров
my $this_hc_number = @_[0];
my $this_hc_paramname = @_[1];

# читаем значение параметра из регулятора
my $result = &return_empty_on_error(&ebusctl("read -f $regulator_busname Hc".$this_hc_number.$this_hc_paramname));
$result =~s /\x{0a}//g;

if ($result eq "")
  {
	$result = "--";
  } 

return $result; 

}

# --------------------------------------------------------------------------------
