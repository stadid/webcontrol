#!/usr/bin/perl

#####################################################
#                                          			#
#  WEBCONTROL GET REGULATOR EXPORT CONFIG script	#
#  Copyright 2023 by Stanislav Didilev     			#
#                                          			#
#####################################################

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

# если запрос слишком велик то выводим сообщение и завершаем скрипт.

if ($ENV{'CONTENT_LENGTH'} > (20*1024)) # макс 20 Kбайт
  {
   # вывод страницы c сообщением об ошибке
   &show_page($page_templates_dir."invalid_request.html");
   exit;
  }

# пытаемся подключится к SQL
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
		if ($permissions_level !=2 and $permissions_level !=1) 
		  {
			# поскольку сохранение конфигурации недоступно для пользователей с правами "только чтение" то выводим соотвествующее сообщение
			&show_page($page_templates_dir."permission_denied_page.html");
		  }
		else # полный уровень доступа
		  {
			# читаем форму (инициализируем поля формы)
			use CGI;
			$query = CGI->new;
			my $this_filename = $query->url_param('file'); 

			# если имя файла не указано
			if ($this_filename eq "") 
			  {
				# выводим сообщение о неправильном запросе
				&show_page($page_templates_dir."invalid_request.html");
			  }
			else # имя файла указано
			  {			
				# просматриваем все файлы и ищем совпадение с файлом из запроса
				
				# флаг совпадения
				my $file_matched = 0;
				
				# читаем список файлов из директории
				my @export_files = &read_subfile_names($param_export_files_dir); 

				# выводим список файлов в цикле
				foreach my $filename (sort @export_files)
				  {
					if (($filename =~/\.txt$/) and $filename eq $this_filename)
					  {
						$file_matched = 1;
						last;
					  }
				  }
				
				# если имя файла совпало - читаем и выводим
				if ($file_matched == 1)
				  {
					# вывод содержимого файла
					my $success_open = 1;   

					open(FILE, $param_export_files_dir.$this_filename) or $success_open = 0;
					binmode FILE;
					@fc= <FILE>; 
					close FILE;    

					if ($success_open == 1)
					  {
						# получаем данные файла
						$flength = (stat($param_export_files_dir.$this_filename))[7]; # the size, in bytes
						$fcc = join("",@fc);
						undef @fc;
					  }
					else # ошибка при открытии файла
					  {
						$this_filename="error.txt";
						$fcc="Ошибка при чтении файла";
						$flength = length($fcc);
					  }
				  }
				else # файл не найден
				  {
					$this_filename="error.txt";
					$fcc="Файл не найден";
					$flength = length($fcc);
				  }
			  
				# вывод потока в браузер
				binmode STDOUT;
					
				print "Content-Length: $flength\n";
				print "Content-Disposition: attachment;filename=$this_filename\n";
				print "Content-Type: application/octet-stream\n\n";
				print $fcc;
			  }

		  }		
	   }
  }

# отключаемся от SQL
&sql_disconnect;

exit;