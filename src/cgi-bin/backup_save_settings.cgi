#!/usr/bin/perl

############################################
#                                          #
#  WEBCONTROL SAVE SETTINGS script	   	   #
#  Copyright 2022 by Stanislav Didilev     #
#                                          #
############################################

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
	local $page_content = "\n\n";
	open (my $fh, '<', $page_templates_dir."integrity_breach.html");
	  {
		local $/;
		$page_content = $page_content.<$fh>;
	  }
	close($fh);

	# выодим страницу
	print $page_content;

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

# используем локаль для правильной работы некоторых функций
use locale;

$cookie_text="";

# пользователь не авторизован - id пользователя пустой
$CUID="";

# если запрос слишком велик то выводим соответствую форму и завершаем скрипт.

if ($ENV{'CONTENT_LENGTH'} > (200*1024)) # макс 200 Kбайт
  {
   # вывод страницы c сообщением об ошибке
   &show_page($page_templates_dir."invalid_request.html");
   exit;
  }

# пытаемся подключится к MySQL
&sql_connect;

# проверка сookie пользователя на валидность (имеется в виду сессионное куки)
if ((&check_user_cookie) != 1) 
  {
    # выводим сообщение о том что пользователь не авторизован
	&show_page($page_templates_dir."unathorized.html");
  }
else # cookie валидное
  {
     # сначала получаем id пользователя из cookie
     $CUID=(split(/\./, &read_cookie("UTN")))[0];
       
	 # получаем уровень доступа для данного userid
	 # 0-только просмотр, 1-обычный пользователь, 2-полный доступ

	 $permissions_level = (&get_userdetails_by_userid($CUID))[3];

	 # если уровень доступа не определен то аварийно завершаем программу
	 if ($permissions_level !~/^\d{1}$/)  
	   {
		 # показываем страницу ошибки БД            
		 &show_page($page_templates_dir."sql_error.html");
	   }
	 else # получен действительный код уровня доступа
	   { 
		if ($permissions_level !=2) 
		  {
			# поскольку экспорт настроек доступен только для пользователей с полным доступом то выводим сообщение об отсутствии прав
			&show_page($page_templates_dir."permission_denied_page.html");
		  }
		else # полный уровень доступа
		  {
			# сначала создаем копию базы
			eval {`sudo sqlite3 $sql_db ".timeout 1000" ".backup $backup_db_file_path"`;};

			# если нет ошибки
		    if ($? == 0)
			  {
				# вывод содержимого файла
				my $success_open = 1;   

				open(FILE, $backup_db_file_path) or $success_open = 0;
				binmode FILE;
				@fc= <FILE>; 
				close FILE;    

				if ($success_open == 1)
				  {
					# получаем данные файла
					$modify_timestamp_epoch = (stat($backup_db_file_path))[9]; # время модификации файла в unix формате
					$flength = (stat($backup_db_file_path))[7]; # the size, in bytes
					$fcc = join("",@fc);
					undef @fc;

					# начало имени файла по умолчанию
					$f_att_filename = "Webcontrol";

					# получаем MAC адрес ethernet адаптера
					my $ethernet_mac = &get_network_adapter_mac_address("ethernet");
							
					# если MAC адрес получен
					if ($ethernet_mac ne "")
					  {
						# убираем двоеточия из MAC адреса
						$ethernet_mac =~ s/://g;

						# заменяем начало имени файла (добавляем мак адрес)
						$f_att_filename = "WBCTRL_".$ethernet_mac;
					  }

					# формируем имя файла
					$f_att_filename = $f_att_filename."_settings_".((localtime($modify_timestamp_epoch))[5] + 1900)."_".sprintf("%02d", ((localtime($modify_timestamp_epoch))[4]+1))."_".sprintf("%02d", (localtime($modify_timestamp_epoch))[3])."_".sprintf("%02d", (localtime($modify_timestamp_epoch))[2]).sprintf("%02d", (localtime($modify_timestamp_epoch))[1]).".db";
				  }
				else # ошибка при открытии файла
				  {
					$f_att_filename="error.txt";
					$fcc="Ошибка при чтении файла резервной копии БД!";
					$flength = length($fcc);
				  }

				# вывод потока в браузер
				binmode STDOUT;
				
				print "Content-Length: $flength\n";
				print "Content-Disposition: attachment;filename=$f_att_filename\n";
				print "Content-Type: application/octet-stream\n\n";
				print $fcc;
			  }
			else
			  {
				# показываем страницу ошибки БД            
				&show_page($page_templates_dir."sql_error.html");
			  }
		  }		
	   }
  }

# отключаемся от MySQL
&sql_disconnect;

exit;