# файл содержащий код дл€ сохранени€ настроек регул€тора в Ѕƒ

# если установлен флажок гор€чей воды
if ($query->param('hotwater') eq "yes")
  {
    # добавл€ем в таблицу опцию гор€чей воды
	$dbh->do("INSERT INTO regulator (optname,optvalue) SELECT 'hotwater_present','yes' WHERE NOT EXISTS(SELECT 1 FROM regulator WHERE optname = 'hotwater_present')");

 	# циркул€ци€ возможно только при наличии гор€чей воды
	if ($query->param('circulation') eq "yes")
	  {
		# добавл€ем в таблицу опцию циркул€ции
		$dbh->do("INSERT INTO regulator (optname,optvalue) SELECT 'circulation_present','yes' WHERE NOT EXISTS(SELECT 1 FROM regulator WHERE optname = 'circulation_present')");
	  }
	else
	  {
		# удал€ем из таблицы опцию циркул€ции
		$dbh->do("DELETE FROM regulator WHERE optname = 'circulation_present'");
	  }
  }
else # если нет √¬— то удал€ем обе опции
  {
	$dbh->do("DELETE FROM regulator WHERE optname = 'hotwater_present'");
	$dbh->do("DELETE FROM regulator WHERE optname = 'circulation_present'");
  }

# провер€ем параметры по отопительным зонам в цикле (всего 9 зон)
for (my $zone_number = 1; $zone_number <= 9; $zone_number+=1)
  {
	# если есть отопительна€ зона 
	if ($query->param("z".$zone_number."present") eq "yes")
	  {
		# добавл€ем в таблицу		
		$dbh->do("INSERT INTO regulator (optname, optvalue) SELECT ?, 'yes' WHERE NOT EXISTS (SELECT 1 FROM regulator WHERE optname = ?)", undef, ("z${zone_number}_present") x 2);
	  }
	else # отопительной зоны нет
	  {
		# удал€ем из таблицы опцию присутсви€		
		$dbh->do("DELETE FROM regulator WHERE optname = ?", undef, "z${zone_number}_present");
	  }
  }

# провер€ем параметры по отопительным контурам в цикле (всего 9 контуров)
for (my $hc_number = 1; $hc_number <= 9; $hc_number+=1)
  {
	# если есть отопительный контур 
	if ($query->param("hc".$hc_number."present") eq "yes")
	  {
		# добавл€ем в таблицу наличие отопительного контура		
		$dbh->do("INSERT INTO regulator (optname, optvalue) SELECT ?, 'yes' WHERE NOT EXISTS (SELECT 1 FROM regulator WHERE optname = ?)", undef, ("hc${hc_number}_present") x 2);
	  }
	else # если нет
	  {
		# удал€ем из таблицы опцию присутсви€		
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

# если необходимо показать температуру и влажность самого 700-го 
if ($query->param("show_700_temp_humidity") eq "yes")
  {
	# добавл€ем в таблицу флаг
	$dbh->do("INSERT INTO regulator (optname,optvalue) SELECT 'show_700_temp_humidity','yes' WHERE NOT EXISTS(SELECT 1 FROM regulator WHERE optname = 'show_700_temp_humidity')");
  }
else # если нет
  {
	# удал€ем из таблицы флаг
	$dbh->do("DELETE FROM regulator WHERE optname = 'show_700_temp_humidity'");
  }


1;