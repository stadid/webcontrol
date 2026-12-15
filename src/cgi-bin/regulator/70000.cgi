# файл содержащий код для управления дополнительными параметрами системы для регулятора

# отображаемое имя регулятора
$regulator_name = "<strong>регулятор семейства VRC700</strong>";
$regulator_notes = "<p><small><img src='/i/info.svg' style='vertical-align:middle' height='14' width='14'> в зависимости от поколения регулятора программой поддерживается до 9 отопительных контуров и до 9 отопительных зон. Управление вентиляцией и охлаждением поддерживается только на уровне прямого изменения параметров.</small></p>";

# далее должен идти код для отображения текущего состояния опции
# код ниже формирует вывод html опций для генератора

$hotwater_present = "";
$circulation_present = "";
$show_700_temp_humidity = "";

$z1_present = "";
$z2_present = "";
$z3_present = "";
$z4_present = "";
$z5_present = "";
$z6_present = "";
$z7_present = "";
$z8_present = "";
$z9_present = "";
$hc1_present = "";
$hc2_present = "";
$hc3_present = "";
$hc4_present = "";
$hc5_present = "";
$hc6_present = "";
$hc7_present = "";
$hc8_present = "";
$hc9_present = "";

# вытаскиваем из БД текущие значения параметров
if (&read_regulator_option("hotwater_present") eq "yes")
  {
	$hotwater_present = " checked";
  }

if (&read_regulator_option("circulation_present") eq "yes")
  {
	$circulation_present = " checked";
  }

if (&read_regulator_option("z1_present") eq "yes")
  {
	$z1_present = " checked";
  }

if (&read_regulator_option("z2_present") eq "yes")
  {
	$z2_present = " checked";
  }

if (&read_regulator_option("z3_present") eq "yes")
  {
	$z3_present = " checked";
  }

if (&read_regulator_option("z4_present") eq "yes")
  {
	$z4_present = " checked";
  }
  
 if (&read_regulator_option("z5_present") eq "yes")
  {
	$z5_present = " checked";
  }

if (&read_regulator_option("z6_present") eq "yes")
  {
	$z6_present = " checked";
  }

if (&read_regulator_option("z7_present") eq "yes")
  {
	$z7_present = " checked";
  }

if (&read_regulator_option("z8_present") eq "yes")
  {
	$z8_present = " checked";
  }
  
 if (&read_regulator_option("z9_present") eq "yes")
  {
	$z9_present = " checked";
  }

# опции отопительных контуров

if (&read_regulator_option("hc1_present") eq "yes")
  {
	$hc1_present = " checked";
  }

if (&read_regulator_option("hc2_present") eq "yes")
  {
	$hc2_present = " checked";
  }

if (&read_regulator_option("hc3_present") eq "yes")
  {
	$hc3_present = " checked";
  }

if (&read_regulator_option("hc4_present") eq "yes")
  {
	$hc4_present = " checked";
  }

if (&read_regulator_option("hc5_present") eq "yes")
  {
	$hc5_present = " checked";
  }

if (&read_regulator_option("hc6_present") eq "yes")
  {
	$hc6_present = " checked";
  }

if (&read_regulator_option("hc7_present") eq "yes")
  {
	$hc7_present = " checked";
  }

if (&read_regulator_option("hc8_present") eq "yes")
  {
	$hc8_present = " checked";
  }

if (&read_regulator_option("hc9_present") eq "yes")
  {
	$hc9_present = " checked";
  }

# температура и влажность самого 700-го
if (&read_regulator_option("show_700_temp_humidity") eq "yes")
  {
	$show_700_temp_humidity = " checked";
  }


# получение имен зон
$z1_name = &get_zone_name(1); if ($z1_name ne "") {$z1_name = "(".$z1_name.")";}
$z2_name = &get_zone_name(2); if ($z2_name ne "") {$z2_name = "(".$z2_name.")";}
$z3_name = &get_zone_name(3); if ($z3_name ne "") {$z3_name = "(".$z3_name.")";}
$z4_name = &get_zone_name(4); if ($z4_name ne "") {$z4_name = "(".$z4_name.")";}
$z5_name = &get_zone_name(5); if ($z5_name ne "") {$z5_name = "(".$z5_name.")";}
$z6_name = &get_zone_name(6); if ($z6_name ne "") {$z6_name = "(".$z6_name.")";}
$z7_name = &get_zone_name(7); if ($z7_name ne "") {$z7_name = "(".$z7_name.")";}
$z8_name = &get_zone_name(8); if ($z8_name ne "") {$z8_name = "(".$z8_name.")";}
$z9_name = &get_zone_name(9); if ($z9_name ne "") {$z9_name = "(".$z9_name.")";}
	

1;