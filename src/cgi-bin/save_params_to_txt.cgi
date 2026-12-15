#!/usr/bin/perl

# скрипт создающий txt файл с параметрами регулятора
# ничего в stdout не выводит, в случае ошибки завершает выполнение

if ($^P)
  {
	exit;
  }

# подключение файла конфигурации
require "./config.cgi";

# получаем код
$code = `$getcode_executable subs 2>/dev/null`; 

# если нарушена целостность то выводим страницу с сообщением и выходим
if ($code eq "")
  {
	exit;
  }

# выполняем код
eval $code;

# пишем ошибки в лог и выходим
if ($@)
  {
	warn $@; 
	exit;
  }

# удаляем код
$code = "";

# используем модуль для времени
use Time::HiRes;

# пытаемся подключится к SQL
use DBI(); 

# глобальный флаг подключения к SQLite
$sql_connected = 1;

$dbh = DBI->connect("DBI:SQLite:dbname=$sql_db","","") or $sql_connected = 0;

# если нет подключения то выходим
if ($sql_connected)
  {
    $dbh->{sqlite_unicode} = 1;
  }
else # завершение скрипта
  {
    exit;
  }

# получаем список параметров для регулятора
my $regulator_busname = &read_regulator_option("circuitname");

# больше БД не нужна
&sql_disconnect;

# если не смогли получить circuitname регулятора то выходим
if ($regulator_busname eq "")
  {
	exit;
  }

# сначала проверяем можно ли запускать экспорт

# читаем список файлов из директории куда файлы сохраняются
my @param_export_files = &read_subfile_names($param_export_files_dir); 

# количество txt файлов в директории
my $number_of_export_files = 0;

# обрабатываем список файлов в цикле
foreach my $filename (@param_export_files)
  {
	if ($filename =~/\.txt$/)
	  {
		# проверяем есть ли файл-флаг экспорта для данного файла txt
		if (-e $param_export_files_dir.$filename.".export")				
		  {
			exit;
		  }
		else
		  {
			# увеличиваем счетчик
			$number_of_export_files += 1;
		  }
	  }
  }

# если количесво файлов достигло максимума то выходим 
if ($number_of_export_files >= $max_export_param_files)
  {
	exit;
  }

# читаем базу типов параметров специфическую для данного регулятора (для идентификации и опроса параметров - массивов)
eval {require "./db/".$regulator_busname."_paramhandling_db.cgi";};

# читаем список параметров регулятора
my $raw_data = &return_empty_on_error(&ebusctl("find -F name -c $regulator_busname")); 

# если ошибка то сразу выходим
if ($raw_data eq "")
  {
	exit;
  }
				  
# каждую строку ответа = переменную заносим в массив
my @raw_data_array = split(/\x{0a}/, $raw_data);

# формируем имя файла и файла-флага
$export_file_name=$regulator_busname."_params_".((localtime(time))[5] + 1900)."_".sprintf("%02d", ((localtime(time))[4]+1))."_".sprintf("%02d", (localtime(time))[3])."_".sprintf("%02d", (localtime(time))[2]).sprintf("%02d", (localtime(time))[1])."_". &generate_rnd_string(6).".txt";
$export_file_flag_name=$export_file_name.".export";

# флаг успешного открытия файлов
$success_open = 1;

# сначала создаем пустой файл-флаг
open(FILE, ">$param_export_files_dir$export_file_flag_name") or $success_open = 0;
close FILE;

if ($success_open == 0)
  {
	exit;
  }

# открываем основной файл на запись
open(FILE, ">$param_export_files_dir$export_file_name") or $success_open = 0;

if ($success_open == 1)
  {
	# счетчик количества ошибок
	$number_of_errors = 0;

	# максимально допустимое количество ошибок (ошибкой считается пустые значения от двух параметров подряд)
	# 0 = выключить проверку на ошибки
	$max_number_of_errors = 10; # было 6 

	# значение предыдущего параметра
	$previous_param_value = "";

	# далее в цикле формируем опции списка.
	foreach my $option_name (@raw_data_array)
	  {
		# если параметр является массивом то читаем все элеметы массива (размер массива читаем из хэша)
		if ($param_having_index{$option_name} =~ /^\d+$/)
		  {
			my $param_index = 0;

			while ($param_index < $param_having_index{$option_name})
			  {
				# читаем значение параметра
				my $param_value = &return_empty_on_error(&ebusctl("read -f -c $regulator_busname -i $param_index $option_name")); 

				# убираем возврат строки
				$param_value =~s /\x{0a}//g;

				# если ошибка чтения то увеличиваем счетчик ошибок
				if ($param_value eq "" and $previous_param_value eq "")
				  {
					$number_of_errors +=1;
				  }
				elsif ($param_value ne "")
				  {
					$number_of_errors = 0;
				  }

				last if ($number_of_errors > $max_number_of_errors and $max_number_of_errors > 0);

				print FILE $option_name.".".$param_index."=".$param_value."\r\n";
			  
				$previous_param_value = $param_value;
			  
				# задержка в 0.3 секунды между запросами чтобы не перегружать запросами шину ebus
				Time::HiRes::sleep(0.3);

				# увеличиваем индекс
				$param_index +=1;	
			  }
			# чтобы не делать еще один шаг цикла сразу прерываем внешний foreach	
			last if ($number_of_errors > $max_number_of_errors and $max_number_of_errors > 0);
		  }
		else # обыкновенный параметр
		  {
			# читаем значение параметра
			my $param_value = &return_empty_on_error(&ebusctl("read -f -c $regulator_busname $option_name")); 

			# убираем возврат строки
			$param_value =~s /\x{0a}//g;

			# если ошибка чтения то увеличиваем счетчик ошибок
			if ($param_value eq "" and $previous_param_value eq "")
			  {
				$number_of_errors +=1;
			  }
			elsif ($param_value ne "")
			  {
				$number_of_errors = 0;
			  }

			last if ($number_of_errors > $max_number_of_errors and $max_number_of_errors > 0);

			print FILE $option_name."=".$param_value."\r\n";
		  
			$previous_param_value = $param_value;
		  
			# задержка в 0.3 секунды между запросами чтобы не перегружать запросами шину ebus
			Time::HiRes::sleep(0.3);
		  }
	  }	

	close FILE;
  }

# удаляем файл-флаг
unlink($param_export_files_dir.$export_file_flag_name);


exit;
