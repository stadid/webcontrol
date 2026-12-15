#!/usr/bin/perl

#############################################
#                                           #
#  WEBCONTROL MAIN ENGINE script	        #
#  Copyright 2022-2026 by Stanislav Didilev #
#                                           #
#############################################

if ($^P)
  {
	exit;
  }

use CGI;

# Переопределяем стандартные методы CGI::param и CGI::url_param,
# чтобы полностью вырезать символы переноса строки (\r и \n) из любого места
# всех входящих POST- и GET-параметров (кроме загружаемых файлов).
{
    # Отключаем предупреждение Perl о переопределении существующих функций (Subroutine redefined)
    no warnings 'redefine';

    # Проходим в цикле по обоим методам получения параметров из формы и URL
    for my $method (qw(param url_param)) 
	  {        
        # Сохраняем ссылку на оригинальный метод из модуля CGI
        my $orig = \&{"CGI::$method"};
        
        # Подменяем метод в таблице символов пакета CGI своей функцией-оберткой
        *{"CGI::$method"} = sub {
            
            # выключаем предупреждение
			local $CGI::LIST_CONTEXT_WARN = 0;
			
			# Если метод вызван в списочном контексте (например, @list = $query->param()),
            # не вмешиваемся и возвращаем оригинальный результат как есть
            #return $orig->(@_) if wantarray;
			
			# очищаем каждую строку массива
			if (wantarray)
			  {               
               my @vals = $orig->(@_);
               for my $v (@vals)
			     {
                   $v =~ s/[\r\n]+//g if defined $v && !ref($v);
                 }
               return @vals;
              }
           
            # Вызываем оригинальный метод CGI и получаем одиночное значение параметра
            my $val = $orig->(@_);
            
            # Полностью удаляем все символы \r и \n по всей строке, только если:
            # 1) параметр был передан (defined $val)
            # 2) это обычная строка, а не файловый дескриптор загружаемого файла (!ref($val))
            $val =~ s/[\r\n]+//g if defined $val && !ref($val);
            
            # Возвращаем очищенное значение обратно в основной код
            return $val;
        };
      }
}

# подключение файла конфигурации
require "./config.cgi";

# страховка на случай неверного content_length
$CGI::POST_MAX = $max_request_size_kb * 1024;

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

# создаем случайное значение для правильной работы ссылок обновления (глобальная переменная)
$rnd = int(rand(999999));

# если запрос слишком велик то выводим соответствую форму и завершаем скрипт.
if ($ENV{'CONTENT_LENGTH'} > ($max_request_size_kb*1024)) # макс допустимый размер запроса в Kбайт
  {
   # вывод страницы c сообщением об ошибке
   &show_page($page_templates_dir."invalid_request.html");
   exit;
  }

# пытаемся подключится к MySQL
&sql_connect;

# читаем форму (инициализируем поля формы)
&read_form_fields;

# проверка сookie пользователя  на валидность (имеется в виду сессионное куки)
# если нет правильного cookie и мы не вводим имя пользователя и пароль или не сбрасываем пароль на значение по умолчанию
# то выводим стандартную форму ввода имени пользователя и пароля

if ((&check_user_cookie) != 1) 
  {
    if ($this_execute eq "recoverpwd")
      {
        &run_action_recoverpwd;
      }
    else
      {
        &run_action_login;
      }
  }
else # cookie валидное
  {
     # сначала получаем id пользователя из cookie
     $CUID=(split(/\./, &read_cookie("UTN")))[0];

     # если валидный пользователь хочет завершить сессию
     if ($this_execute eq "logout")  
       {
         &run_action_logout;
       }
     else # если запрошиваются рабочие действия 
       {
         # если пользователь авторизован то сбрасывать пароль и проходить процедуру авторизации не надо
         if ($this_execute eq "login" or $this_execute eq "recoverpwd")
           {
             $this_execute ="";
           }
       
         # получаем уровень доступа для данного userid
         # 0-только просмотр, 1-обычный пользователь, 2-полный доступ

         $permissions_level = (&get_userdetails_by_userid($CUID))[3];

         # если уровень доступа не определен то аварийно завершаем программу
         if ($permissions_level !~/^(0|1|2)$/)  
           {
             # показываем страницу ошибки БД            
             &show_page($page_templates_dir."sql_error.html");
           }
         else # получен действительный код уровня доступа
           { 
              # проверяем формат имени запрашиваемого действия
              if ($this_execute eq "" or $this_execute =~/[^A-Za-z0-9]+/)
                {
                  # если действия нет то запускаем действие по умолчанию
                  $this_execute = &get_default_execute; 
                }
  
			  # инициализируем  preloader
			  my $js_preloader = "";

			  # проверяем нужно ли выводить preloader для данной страницы
			  if ($show_page_loader{$this_execute} == 1)
				{
				  $js_preloader = $link_pageloader_js; 
				}
			     
               # задаем заголовок верхнего меню в зависмости от выполняемого действия
               $header_title = "<a href='/cgi-bin/webcontrol.cgi?exec=".$this_execute."&rnd=".$rnd."' class='headerlink' id='header-title' $js_preloader>".$menu_name{$this_execute}."</a>";

               # создание доступных пунктов меню на основе уровня доступа и текущего запрашиваемого действия
               $menu = &generate_user_menu($this_execute);

               # выполняем действие
               &run_action($this_execute);
           }
       }
  }

# отключаемся от MySQL
&sql_disconnect;

exit;
