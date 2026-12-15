# файл содержащий код для сохранения настроек регулятора в БД

# читаем доступно ли приготовление горячей воды в регуляторе
my $hwc_present_in_the_system = &return_empty_on_error(&ebusctl("read -f $regulator_busname -n HwcEnabled"));

# убираем возврат строки
chomp($hwc_present_in_the_system);

# если установлен флажок горячей воды (и приготовление горячей воды доступно в системе)
if ($query->param('hotwater') eq "yes" and $hwc_present_in_the_system eq "1")
  {
    # добавляем в таблицу опцию горячей воды
	$dbh->do("INSERT INTO regulator (optname,optvalue) SELECT 'hotwater_present','yes' WHERE NOT EXISTS(SELECT 1 FROM regulator WHERE optname = 'hotwater_present')");

 	# циркуляция возможно только при наличии горячей воды
	if ($query->param('circulation') eq "yes")
	  {
		# добавляем в таблицу опцию циркуляции
		$dbh->do("INSERT INTO regulator (optname,optvalue) SELECT 'circulation_present','yes' WHERE NOT EXISTS(SELECT 1 FROM regulator WHERE optname = 'circulation_present')");
	  }
	else
	  {
		# удаляем из таблицы опцию циркуляции
		$dbh->do("DELETE FROM regulator WHERE optname = 'circulation_present'");
	  }
  }
else # если нет ГВС то удаляем обе опции
  {
	$dbh->do("DELETE FROM regulator WHERE optname = 'hotwater_present'");
	$dbh->do("DELETE FROM regulator WHERE optname = 'circulation_present'");
  }

# проверяем параметры по отопительным зонам в цикле (всего 9 зон)
for (my $zone_number = 1; $zone_number <= 9; $zone_number+=1)
  {
	# если есть отопительная зона 
	if ($query->param("z".$zone_number."present") eq "yes")
	  {
		# добавляем в таблицу		
		$dbh->do("INSERT INTO regulator (optname, optvalue) SELECT ?, 'yes' WHERE NOT EXISTS (SELECT 1 FROM regulator WHERE optname = ?)", undef, ("z${zone_number}_present") x 2);
	  }
	else # отопительной зоны нет
	  {
		# удаляем из таблицы опцию присутсвия		
		$dbh->do("DELETE FROM regulator WHERE optname = ?", undef, "z${zone_number}_present");
	  }
  }

# проверяем параметры по отопительным контурам в цикле (всего 9 контуров)
for (my $hc_number = 1; $hc_number <= 9; $hc_number+=1)
  {
	# если есть отопительный контур 
	if ($query->param("hc".$hc_number."present") eq "yes")
	  {
		# добавляем в таблицу наличие отопительного контура		
		$dbh->do("INSERT INTO regulator (optname, optvalue) SELECT ?, 'yes' WHERE NOT EXISTS (SELECT 1 FROM regulator WHERE optname = ?)", undef, ("hc${hc_number}_present") x 2);
	  }
	else # если нет
	  {
		# удаляем из таблицы опцию присутсвия		
		$dbh->do("DELETE FROM regulator WHERE optname = ?", undef, "hc${hc_number}_present");
	  }
  }

# сохранение семейства теплогенератора
if (&read_regulator_option("heatercircuitname") ne "" and &read_regulator_option("heatermodel") eq "")
  {
	my $heater_series = $query->param('heaterseries');
	
	if ($heater_series eq "")
	  {
		$dbh->do("DELETE FROM regulator WHERE optname = 'heaterseriescode'");
	  }
	elsif($heater_series =~/^[A-Za-z0-9_]+$/) 
	  {		
		$dbh->do("INSERT OR REPLACE INTO regulator (optname, optvalue) VALUES ('heaterseriescode', ?)", undef, $heater_series);
	  }	
  }

# если необходимо показать температуру и влажность самого 720-го 
if ($query->param("show_720_temp_humidity") eq "yes")
  {
	# добавляем в таблицу флаг
	$dbh->do("INSERT INTO regulator (optname,optvalue) SELECT 'show_720_temp_humidity','yes' WHERE NOT EXISTS(SELECT 1 FROM regulator WHERE optname = 'show_720_temp_humidity')");
  }
else # если нет
  {
	# удаляем из таблицы флаг
	$dbh->do("DELETE FROM regulator WHERE optname = 'show_720_temp_humidity'");
  }


1;