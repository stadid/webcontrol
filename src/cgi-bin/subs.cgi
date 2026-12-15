
#############################################
#                                    		#
#  Webcontrol common core subs         		#
#  Copyright 2022-2026 by Stanislav Didilev #
#                                      		#
#############################################



# самые главные сообщение в программе
$evaluation_banner = "<center><p class='errtext'><img src ='/i/preview.svg' width='23' height='23' style='vertical-align:middle'>&nbsp;&nbsp;<strong><a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=licensing&rnd=$rnd' class='errtextlink'>ознакомительная версия</a></strong></p></center>";
$telegram_evaluation_banner = "<b>Вы используете ознакомительную версию ПО. Если возможности программы Вас устраивают, пожалуйста купите полную версию. Этим Вы поддержите труд автора и поспособствуете развитию ПО.</b>\n\n";

$evaluation_banner_licanse_error = "<center><p class='errtext'><img src ='/i/preview.svg' width='23' height='23' style='vertical-align:middle'>&nbsp;&nbsp;<strong><a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=licensing&rnd=$rnd' class='errtextlink'>ознакомительная версия</a></strong><small><br>ошибка проверки лицензии</small></p></center>";
$telegram_evaluation_banner_license_error = "<b><i>Не удалось проверить лицензию. Программа переведена в ознакомительный режим.\n\nЕсли регулятор не менялся, то для устранения даной ошибки попробуйте перезапустить службу EBUSD. Это можно сделать в веб-интерфейсе программы на странице [Настройки] - [Настройка параметров работы EBUSD].</i></b>\n\n";

# глобальный флаг наличия ограничений
$eval_limitation = 0;


# файл содержащий все подпрограммы чтобы их можно 
# было использовать для всех скриптов


# ================== тут кончается сказка и начинается чистая правда (sub begin) ====================

# функция читает некоторые поля формы

sub read_form_fields{

use CGI;

$query = CGI->new;
$this_rm = $query->request_method;

if ($this_rm eq "POST")
  {
    $this_query_type="post";
    $this_execute = lc($query->param('exec')); 
    $this_todo = lc($query->param('todo')); 
    $this_subaction = lc($query->param('subaction')); 
  }

if ($this_rm eq "GET")
  {
    $this_query_type="get";
    $this_execute = lc($query->url_param('exec')); 
    $this_todo = lc($query->url_param('todo')); 
    $this_subaction = lc($query->url_param('subaction'));  
 }

return;
}

# --------------------------------------------------------------------------------

# функция выставляет глобальный флаг о наличии ограничений (ознакомительная версия)
# ничего не возвращает

sub check_eval_limitations{

# если регулятор опознан но лицензия не обнаружена то выводим сообщение об ознакомительной версиии
if (($lic_activated eq "" or $lic_activated eq "no") and $regulator_identified ne "" and $regulator_identified ne "no")
  {
	# выставляем флаг ознакомительной версии
	$eval_limitation = 1;
  }

return;

}

# --------------------------------------------------------------------------------

# ГЛОБАЛЬНОЕ подключение к базе SQLite

sub sql_connect{

use DBI(); 

# глобальный флаг подключения к SQLite
$sql_connected = 1;

$dbh = DBI->connect("DBI:SQLite:dbname=$sql_db","","") or $sql_connected = 0;

# если нет подключения то выводим сообщение об ошибке

if ($sql_connected)
  {
    $dbh->{sqlite_unicode} = 1;
  }
else
  {
    # вывод окна о сообщении что ничего не работает
    &show_page($page_templates_dir."sql_error.html");

    # аварийное завершение скрипта
    exit;
  }

return;
}

# --------------------------------------------------------------------------------

# ГЛОБАЛЬНОЕ отключение от базы SQLite

sub sql_disconnect{

if ($sql_connected)
  {
    # если подключены то отключаемся от базы
    $dbh->disconnect();
  }

return;
}

# --------------------------------------------------------------------------------

# вывод HTML страницы (на входе получает адрес шаблона, и cookie если есть)

sub show_page {

my $template_location = @_[0];
my $cookie_data =  @_[1];


# html каркас ответа - заголовок

# если cookie не пусто - то он добавляется в заголовок

if ($cookie_data ne "")
  {
    # делаем cookie живущим 10 лет
    my $cookie_max_age = 10 * 365 * 24 * 60 * 60;  

    print "Set-Cookie: ".$cookie_data."; path=/cgi-bin/; Max-Age=$cookie_max_age; HttpOnly; SameSite=Strict\n";
  }

print "Content-type: text/html;charset=windows-1251"; 
print "\n\n";
print &ssi_include($template_location); 

return;
}

# --------------------------------------------------------------------------------

# чтение cookie (на входе получает имя параметра cookie)

sub read_cookie{

use CGI;
my $cgi = new CGI;
my $cookie_value="";

# чтение входных параметров

my $cookie_name = @_[0];

if ($cookie_name ne "")
  {
    $cookie_value = $cgi->cookie($cookie_name); 
  }

return $cookie_value;
}

# --------------------------------------------------------------------------------

# почти как функция SSI include - включает текст файла в страницу - в качестве параметров получает путь к файлу
# обновление!заменяет все переменные  вида $varname  или $varname. в файле их значениями.

sub ssi_include{

# чтение входных параметров
my $file_to_open = @_[0];
my $error_text = "Файл не найден"; 

open (FILE, "$file_to_open") or return $error_text;
my @output_text =<FILE>; # читаем файл в массив
close(FILE);

{
 no strict 'refs';
 foreach my $string (@output_text)
   {
 	# замена в файле конструкции $переменная. на значение переменной (точка поглощается)
 	$string =~ s/\$([a-zA-Z_]\w*)\./defined ${"main::$1"} ? ${"main::$1"} : ""/ge;
 
 	# замена в файле конструкции $переменная на значение переменной
 	$string =~ s/\$([a-zA-Z_]\w*)/defined ${"main::$1"} ? ${"main::$1"} : ""/ge;
   }
}

# возврат значения
return @output_text;
} 

# --------------------------------------------------------------------------------

# функция проверки cookie пользователя (возвр. 0 - если куки неправльное или нет сессии, 1 - если куки ок)

sub check_user_cookie {

# подключаем нужные стандартные модули
use Digest::HMAC_MD5 qw(hmac_md5_hex);

# читаем данные из cookie (если он вообще есть)
my($cookie_CUID,$cookie_RSID) = split(/\./, &read_cookie("UTN"));

# первичная проверка данных из cookie
if ($cookie_CUID !~/^[0-9]{1,3}$/ or $cookie_RSID eq "") {return 0;}


#далее получение token'a пользователя из базы
my $this_sql_error=0;

my $sth = $dbh->prepare("SELECT token FROM users WHERE userid=?1") or $this_sql_error=1;
my $rv=$sth->execute($cookie_CUID) or $this_sql_error=1;


if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
    my $this_session_token = $row[0];
    $sth->finish();

    if ($this_session_token eq "") {return 0;}

    # вычисляем возможное значение cookie
    my $generated_utn = hmac_md5_hex($ENV{'HTTP_USER_AGENT'}.$this_session_token."extra_text");

    # вычленяем из куки значимую часть
    my $this_cookie_data = lc(substr($cookie_RSID, 16,32)); 

   if ($generated_utn eq $this_cookie_data) {return 1;}
  }

return 0;
}

# --------------------------------------------------------------------------------

sub run_action{

# чтение входных параметров
my $action_name = @_[0];

if ($action_name ne "" and $action_name !~/[^A-Za-z0-9]+/)
  {
	# получаем cgi имя файлов регулятора (не пусто если выбран регулятор)
	my $regulator_cgi_filename = &read_regulator_option("cgifilename");

	# если регулятор не выбран, но требуется выполнить специфический файл для обработки действия
	if ($regulator_cgi_filename eq "" and $regulator_specific_action_file_required{$action_name} == 1)  
	  {
		# выводим сообщение о том что регулятор не выбран
		$action_output = join("",&ssi_include($page_templates_dir."regulator_not_set.html"));

		# показываем страницу                
		&show_page($page_templates_dir."page_template.html", $cookie_text);

		return;
	  }
	
	# инициализируем путь к файлу действия
	my $action_file_path = "";
	
	# далее в зависимости от типа действия формируем путь к файлу действия
	if ($regulator_specific_action_file_required{$action_name} == 1)
	  {
		# если требуется выполнение действия требующее наличия регулятора, то до его запуска проверяем подключен ли адаптер и есть ли сигнал в шине
		my ($adapter_present, $ebus_connected) = &check_ebus_adapter_present_connected_to_ebus;

		# проверяем определние адаптера
		if ($adapter_present ne "yes" or $ebus_connected ne "yes")
		  {
			# сообщение об ошибке
			local $action_output = join("",&ssi_include($page_templates_dir."adapter_or_ebus_error.html")); 

			# показываем страницу                
			&show_page($page_templates_dir."page_template.html", $cookie_text);

			return;
		  }

		# если регулятор выбран то пытаемся загрузить его файл с общими функциями 
		if ($regulator_cgi_filename ne "")
		  {
			my $common_subs_fname = $regulator_cgi_filename."_common_subs";
			eval `$getcode_executable \./regulator/$common_subs_fname $checks_passed 2>/dev/null`; 
		  }

		$action_file_path = "./regulator/".$regulator_cgi_filename."_".$action_name;
	  }
	else
	  {
		$action_file_path = "./actions/".$action_name;
	  }

	# получаем код действия
	$actioncode = `$getcode_executable $action_file_path $checks_passed 2>/dev/null`; 

	# если нарушена целостность то выводим страницу с сообщением и выходим
	if ($actioncode ne "")
	  {
		
		#print "\n\n";
		#print $actioncode;
		#exit;
		
		# выполняем код
		eval $actioncode;

		# пытаемся записать ошибку в лог и выводим предупреждение
		if ($@)
		  {
			warn $@; 
			&show_page($page_templates_dir."action_run_error.html");
		  }
		# удаляем код
		$actioncode = "";
	  }
	else
	  {
		 &show_page($page_templates_dir."action_missing.html");
	  }
  }

return;

}

# --------------------------------------------------------------------------------

# функция возвращает массив с данными пользователя из БД по его id
# если пользователя нет или ошибка - возвращает пустой массив.
# возвращает массив (!) значений


sub get_userdetails_by_userid{

my $this_userid = @_[0];

my @row;
my $this_sql_error=0;

my $sth = $dbh->prepare("SELECT username, password, token, permissions, usertag FROM users WHERE userid = ?1") or $this_sql_error=1;
$sth->execute($this_userid) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    @row = $sth->fetchrow_array();
    $sth->finish();
  }

return @row;

}

# --------------------------------------------------------------------------------

# функция пытается получить id пользователя из БД по его имени пользователя
# если пользователя нет или ошибка - возвращает пусто.

sub get_userid_by_username{

my $this_username = @_[0];
my $this_userid = "";

my $this_sql_error=0;

my $sth = $dbh->prepare("SELECT userid FROM users WHERE LOWER(username) = LOWER(?1)") or $this_sql_error=1;
$sth->execute($this_username) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
    $this_userid = $row[0];
    $sth->finish();
   }

return $this_userid;

}

# --------------------------------------------------------------------------------

# функция проверяет наличие пользователя с таким id. если пользователь есть то возвращает 1 
# если пользователя нет или ошибка - возвращает 0.

sub check_userid_present{

my $this_userid = @_[0];

my $this_sql_error=0;
my $userid_present=0;

if ($this_userid !~/^[0-9]{1,2}$/) 
  {
   return 0;
  }

my $sth = $dbh->prepare("SELECT 1 FROM users WHERE userid = ?1") or $this_sql_error=1;
$sth->execute($this_userid) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
    if ($row[0] == 1) {$userid_present = 1;}
    $sth->finish();
  }

return $userid_present;

}

# --------------------------------------------------------------------------------

# функция создает html код меню пользователя вверху окна
# получает название текущего действия 

sub generate_user_menu {

# чтение входных параметров
my $current_action_name   = @_[0];

my $menu_html="";

# цикл по всем пунктам меню, очередность которых содержится в массиве
foreach my $keyname (@menu_sort)
       {
          $keyname = lc($keyname);

          # проверяем не совпадает ли действие с текущим и доступен ли этот пункт меню для данного уровня доступа
          if ($keyname ne $current_action_name)
            {
			  # инициализируем  preloader
			  my $js_preloader = "";

			  # проверяем нужно ли выводить preloader для данной страницы
			  if ($show_page_loader{$keyname} == 1)
				{
				  $js_preloader = $link_pageloader_js;  
				}

			  # добавляем строку в меню
              $menu_html=$menu_html."<li><a href='/cgi-bin/webcontrol.cgi?exec=".$keyname."&rnd=".int(rand(999999))."' class='menulink' $js_preloader>".$menu_name{$keyname}."</a></li>\n";
            }
       }

return $menu_html;

}

# --------------------------------------------------------------------------------

# функция заменяет консольный TCP клиент ebusctl
# на входе получает команды, на выходе ответ от ebusd 
# в случае возникновения ошибки при подключении или обмене данными возвращает пусто. 

sub ebusctl{

use IO::Socket::INET;
use Encode;

my $this_request = @_[0];

# убираем переводы строк, чтобы исключить отправку второй команды в ebusd
$this_request =~ s/[\r\n]+//g;

if ($this_request eq "")
  {
    return "";
  }

my $response = "";

my $socket = IO::Socket::INET->new(
PeerAddr=> $ebusd_servername,
PeerPort => $ebusd_serverport,
Proto => 'tcp',
Timeout => $ebusd_connection_timeout,
Type => SOCK_STREAM) or return "";

# устанавливаем таймаут на чтение ответа из сокета (используем $ebusd_connection_timeout) или 5 сек (если $ebusd_connection_timeout не задано)
my $read_timeout = pack('l!l!', int($ebusd_connection_timeout || 5), 0);
$socket->setsockopt(SOL_SOCKET, SO_RCVTIMEO, $read_timeout);

# отправляем запрос
if (!$socket->send("$this_request\n", 0))
  {
    $socket->close();
    return "";
  }

# получаем ответ

# устанавливаем символ новой строки - разделитель для цикла while
local $/ = "\x{0a}";

while (<$socket>)
    {
	  # если встречаем пустую строку то прерываем цикл т.к. это конец ответа
      last if ($_ eq "\x{0a}");
  
      # добавляем строки в ответ
	  $response=$response.$_;
    }

# Закрываем сокет
$socket->close();

# перекодируем ответ из кодировки консоли (UTF-8) в кодировку 1251
$response = encode('Windows-1251', decode('UTF-8', $response));

return $response;

}

# --------------------------------------------------------------------------------

# ф-ция возврашает случайную шестнадцатиричную строку - получает длину строки в 16-ричных символах

sub generate_rnd_hex_string {

my $length = @_[0];
my $rand_hex = join "", map { unpack "H*", chr(rand(256)) } 1..$length;

return $rand_hex;

}

#-----------------------------------------------------------------------------------

# ф-ция возврашает уникальный буквенно-цифровой id - получает длину id
sub generate_rnd_string {

my $length = @_[0];
my $uniqueid;

my $i;
my $j;

for ($i=0; $i< $length;)
   {
     # создание случайного символа 
     $j = chr(int(rand(127)));

     #добавление символа
     if ($j =~ /[a-zA-Z0-9]/)
       {
        $uniqueid .=$j;
        $i++;
       }
   }

# делаем все буквы строчные
$uniqueid = lc($uniqueid);

return $uniqueid;

}

#-----------------------------------------------------------------------------------

# функция читает опции регулятора из соответствующей таблицы БД
# получает имя опции и возвращает значение, в случае ошибки возвращает пусто

sub read_regulator_option{

my $option_name = @_[0];
my $option_value = "";

if ($option_name eq "")
  {
	return "";
  }

my $this_sql_error=0;

my $sth = $dbh->prepare("SELECT optvalue FROM regulator WHERE LOWER(optname) = LOWER(?1)") or $this_sql_error=1;
$sth->execute($option_name) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
	$option_value =$row[0];
	$sth->finish();
  }

return $option_value;

}
 
# --------------------------------------------------------------------------------

# функция читает опции уведомлений из соответствующей таблицы БД
# получает имя опции и возвращает значение, в случае ошибки возвращает пусто

sub read_notifications_option{

my $option_name = @_[0];
my $option_value = "";

if ($option_name eq "")
  {
	return "";
  }

my $this_sql_error=0;

my $sth = $dbh->prepare("SELECT optvalue FROM notifications WHERE LOWER(optname) = LOWER(?1)") or $this_sql_error=1;
$sth->execute($option_name) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
	$option_value =$row[0];
	$sth->finish();
  }

return $option_value;

}
 
 
 
 # --------------------------------------------------------------------------------

# функция читает опции VPN из соответствующей таблицы БД
# получает имя опции и возвращает значение, в случае ошибки возвращает пусто

sub read_vpn_option{

my $option_name = @_[0];
my $option_value = "";

if ($option_name eq "")
  {
	return "";
  }

my $this_sql_error=0;

my $sth = $dbh->prepare("SELECT optvalue FROM vpn WHERE LOWER(optname) = LOWER(?1)") or $this_sql_error=1;
$sth->execute($option_name) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
	$option_value =$row[0];
	$sth->finish();
  }

return $option_value;

}
 
# --------------------------------------------------------------------------------

# функция возвращает html код строк с доступными параметрами устройства
# получает circuitname устройства и текст-префикс который нужно показать перед началом названием параметра)
# третьим параметром (опционально) получает сочетание "circuit_name;param_name" для выбора этой записи
# в случае ошибки возвращает пусто.

sub generate_circuit_available_params_list_html {

# чтение входных параметров
my $circuit_name = @_[0];
my $prefix       = @_[1];
my ($select_circuitname, $select_paramname) = split (/;/, @_[2] );

# читаем все доступные параметры устройтсва
my $raw_data = &return_empty_on_error(&ebusctl("find -F name -c $circuit_name")); 

# если ошибка то сразу выходим
if ($raw_data eq "")
  {
	return "";
  }
				  
# каждую строку ответа = переменную заносим в массив
my @raw_data_array = split(/\x{0a}/, $raw_data);
$raw_data = "";

my $options_html = "";
					
# далее в цикле формируем опции списка.
foreach my $string (@raw_data_array)
  {
	my $show_translation = "";
	my $selected = "";

	# если есть перевод указываем его вместо имени параметра
	if ($param_translation{$string} ne "")
	  {
		$show_translation = $param_translation{$string};
	  }
	else
	  {
		$show_translation = $string;
	  }

	# если $select_circuitname и $select_paramname совпадают с текущими то выбираем строку списка 
	if ($select_circuitname eq $circuit_name and $select_paramname eq $string and $select_paramname ne "")
	  {
		$selected = " selected";
	  }
	
	# добавляем строку опций
	$options_html = $options_html.'<option value="'.$circuit_name.";".$string.'"'.$selected.">".$prefix.$show_translation."</option>\n";
  }

return $options_html;

}

#-----------------------------------------------------------------------------------

# функция получает строку - ответ от ebusd. в случае ошибки (ответ начинается с "ERR:" или "usage:") возвращает пусто
sub return_empty_on_error {

my $ebusd_reply = @_[0];

# если мы получили валидное название зоны то возвращаем его
if ($ebusd_reply ne "" and (substr($ebusd_reply,0,4)) ne "ERR:" and (substr($ebusd_reply,0,6)) ne "usage:")
  {
	return $ebusd_reply;
  }

return "";

}

#-----------------------------------------------------------------------------------

# ф-ция удаления символов, которые могут повредить HTML из полей ввода на выходе 
# также удаляет лишние пробелы
# получает переменную, а также тип поля [пусто|textarea|emulation|nohtmlsigns|] и возвращает переменную - очищенную от них.

sub prepaire_SAFE_text {

my $string = @_[0];
my $field_type = @_[1];

# убираем много последовательных пробелов - преобразуем в 1
$string =~ s/ +/ /g;

# убираем последний пробел
$string =~ s/ $//g;

# убираем первый пробел
$string =~ s/^ //g;

# убираем нежелательные символы 
$string =~ s/\&\S+/\&/g;

# убираем все кавычки только в случае текстового поля
if ($field_type ne "emulation" and $field_type ne "textarea")
  {
    $string =~ s/"//g;
	$string =~ s/'//g;
  }

if ($field_type ne "textarea")
  {
    $string =~ s/\n//g;  # возврат строки
    $string =~ s/\cM//g; # возврат каретки 
  }


# специальный режим для удаления знаков <>
if ($field_type eq "nohtmlsigns")
  {
    $string =~ s/<//g;
    $string =~ s/>//g;
  }

# удаление символов табуляции
$string =~ s/\t//g;  # символ табуляции

return $string;
}

# --------------------------------------------------------------------------------

# чтение файлов в директории

sub read_subfile_names {

# чтение входных параметров
my $parent_dir = @_[0];

# очистка массива
my @subfile_names;

# флаг 
my $can_count=1;

# объявляем локальные переменные
my $f;

# если директория существует то читаем список файлов, иначе - ошибка

        opendir(DIR, $parent_dir) or $can_count=0;

        if ($can_count)
        {
        foreach $f(readdir(DIR))
            {
	    next if( -d $parent_dir.$f);
            next if($f eq "." or $f eq "..");

            # запихиваем имя директории в массив
            push (@subfile_names,"$f");
            }
        }

closedir(DIR);

# возврат массива содержащего имена помещенных в директорию файлов
return (@subfile_names);

}

# --------------------------------------------------------------------------------

# ф-ция преобразования символов, которые могут повредить HTML на выходе 
# получает переменную, и возвращает переменную - очищенную от них.

sub do_not_allow_html_output {
my $string = @_[0];

 $string =~ s/\&/&amp;/g;
 $string =~ s/</&lt;/g;
 $string =~ s/>/&gt;/g;
 $string =~ s/\n/<br>/g; # возврат строки

return $string;
}

# --------------------------------------------------------------------------------

# функция выводит справку по всем доступным командам бота
# никаких параметров не получает

sub run_bot_cmd_help{

my $return_text = "<strong>Справка по доступным командам:</strong>\n\n";

# далее выводим справку по командам из хэша
foreach my $botcmd_pos (sort { $a <=> $b } keys %bot_commands_help_cmdname)
	{
		# читаем справочный текст по командам из соответствующих хэшей
		my $bot_cmd_name = $bot_commands_help_cmdname{$botcmd_pos};
		my $bot_cmd_desc = $bot_commands_help_cmddesc{$botcmd_pos};
		
		# добавляем справку по команде
		$return_text = $return_text."<strong>$bot_cmd_name</strong>\n$bot_cmd_desc\n\n";
	}

return $return_text;

}

# --------------------------------------------------------------------------------

# функция возвращает IP адреса всех интерфейсов для отправки через telegram бота
# ничего не получает 

sub run_bot_cmd_address { 

# возвращаемый текст
my $address_text = "";

# читаем имена и тип интерфейсов и заносим в массив
my @connections_list = `sudo nmcli -t --colors no -f NAME,TYPE con show 2>&1`;

# убираем символ возврата из каждой строки массива
chomp @connections_list;

# цикл по всем найденным Wifi сетям 
foreach my $string (@connections_list)
       {
		# получаем данные о оединении - разделитель значений двоеточие
		my ($interface_name, $interface_type) = split(/:/, $string);

		# пытаемся получить IP для интерфейса с таким именем	
		my $escaped_if = &escape_bash($interface_name);
		my $ipv4 = `sudo nmcli -t -g IP4.ADDRESS con show $escaped_if 2>&1`;


		if ($ipv4 =~/^([0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3})\//)
		  {
			my $found_ip = $1;

			if ($interface_type =~/ethernet/)
			  {
				$address_text = $address_text."Ethernet: $found_ip\n";
			  }
			elsif($interface_type =~/wireless/)
			  {
				$address_text = $address_text."WiFi: $found_ip\n";
			  }
			elsif($interface_type =~/vpn/)
			  {
				$address_text = $address_text."VPN: $found_ip\n";
			  }  
		  }
	   }
if ($address_text eq "")
  {
	$address_text = "Не удалось получить IP адреса интерфейсов.";
  }

return $address_text;

}

# --------------------------------------------------------------------------------

# команда бота возвращает статус VPN и пытается включить его если использована команда "впн вкл"
# ничего не получает 

sub run_bot_cmd_vpn { 

# получаем полный текст команды
my $bot_cmd_text = @_[0];

# флаг команды на включения впн
my $enable_vpn_cmd = 0;

if ($bot_cmd_text =~ /впн вкл/)
  {
	$enable_vpn_cmd = 1 ;
  }


# возвращаемый текст
my $vpn_status = "";

# сначала проверяем статус профиля webcontrol
my $retVal = `nmcli -t --fields IP4.ADDRESS con show webcontrol 2>&1`;

# на всякий случай преобразуем возвращаемый текст в кодировку 1251
$retVal = encode('Windows-1251', $retVal);

# убираем символы конца строки
$retVal =~ s/\r+//g;
$retVal =~ s/\n+//g;

# если есть ошибки
if ($? != 0)
  {
	# если такого профиля VPN соединения нет
	if ($retVal =~ /no such connection profile/)
	  {
		# выводим сообщение
		$vpn_status ='VPN соединение не настроено (не создан профиль)';
		
		# если передана команда на включение VPN
		if ($enable_vpn_cmd)
		  {
			$vpn_status = $vpn_status."\nвключение VPN невозможно";
		  }
	  }
	else
	  {
		# если диагностика ошибки не пустая то выводим ее
		if ($retVal ne "")
		  {
			$retVal=": ".$retVal;
		  }
	
		# выводим сообщение об ошибке
		$vpn_status ="ошибка чтения состояния VPN соединения$retVal";

		# если передана команда на включение VPN
		if ($enable_vpn_cmd)
		  {
			$vpn_status = $vpn_status."\nвключение VPN невозможно";
		  }
	  }
  }
else # ошибок нет
  {
	# проверяем разрешено ли VPN соединение
	my $vpn_enabled = &read_vpn_option("vpn_enabled");
	
	# проверяем установлено ли соединение 
	if ($retVal =~/.+:([0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3})\//)
	  {
		my $uzhe = "";
		
		# если передана команда на включение VPN
		if ($enable_vpn_cmd)
		  {
			$uzhe = " уже";
		  }
		
		# подключены - выводим IP адрес клиента
		$vpn_status = "VPN соединение$uzhe установлено\nадрес устройства: <b>$1</b>";
	  }
	elsif ($vpn_status eq "") # если нет ошибок 
	  {
		if ($vpn_enabled eq "yes")
		  {
			my $uzhe = "";
		
			# если передана команда на включение VPN
			if ($enable_vpn_cmd)
			  {
				$uzhe = " уже";
			  }
			
			# выводим штатное сообщение об ожидании установки соединения
			$vpn_status = "VPN соединение настроено и$uzhe разрешено\nожидается соединение...\n<i>(макс. время ожидания: ".&get_webcontrol_cron_time_period_minutes." минут)</i>";
		  }
		else
		  {
			if ($enable_vpn_cmd)
			  {
				# разрешаем соединение и выводим соответствующее сообщение
				$dbh->do("INSERT OR REPLACE INTO vpn (optname,optvalue) VALUES ('vpn_enabled','yes')");

				# проверяем включение соединения
				if ((&read_vpn_option("vpn_enabled")) eq "yes")
				  {
					# выводим штатное сообщение об ожидании установки соединения
					$vpn_status = "VPN соединение разрешено\nожидается соединение...\n<i>(макс. время ожидания: ".&get_webcontrol_cron_time_period_minutes." минут)</i>";
				  }
				else
				  {
					$vpn_status = "ошибка при включении VPN соединения";
				  }
			  }
			else
			  {
				# профиль есть, но соединение не разрешено
				$vpn_status = "VPN соединение настроено, но не разрешено";
			  }
		  }
	  }
  }

return $vpn_status;

}

# --------------------------------------------------------------------------------

# функция читает ключ активации аварийного восстановления хранящийся в файле recoverykey.txt
# никаких параметров не получает
# если файл не существует, произошла ошибка при открытии или файл имеет неправильный формат то возвращает пусто

sub get_recovery_key{

my $recovery_key;

if (!-e $recovery_dir."recoverykey.txt")
  {
	return "";
  }


# читаем файл
open (FILE, $recovery_dir."recoverykey.txt") or return "";
my $recovery_key =<FILE>; # читаем файл в переменную
close(FILE);

chomp($recovery_key);

# проверяем формат ключа (латинских буквы + цифры, 32 символа)
if ($recovery_key !~/^[a-zA-Z0-9]{32}$/)
  {
	return "";	
  }


# возврат значения
return $recovery_key;

} 

# --------------------------------------------------------------------------------

# фунция создает уникальный ключ активации и записывает его в файл recoverykey.txt
# ничего не возвращает, даже если ошибка 

sub generate_recovery_key{
	
# записываем файл
open(FILE, ">".$recovery_dir."recoverykey.txt") or return "";

# создаем случайный ключ
my $recovey_key = &generate_rnd_string(32);

# записываем ключ в файл
print FILE $recovey_key."\n";

close(FILE);

return;
}

# --------------------------------------------------------------------------------

# функция включает и выключает SSH доступ, получает команду on или off
# при ошибке ничего не возвращает

sub manage_ssh{

# читаем команду
my $ssh_cmd = @_[0];	

if ($ssh_cmd eq "on")
  {
	# включение и запуск сервиса
	eval {`sudo systemctl enable ssh 2>&1`;};
	eval {`sudo systemctl start ssh 2>&1`;};
  }
elsif ($ssh_cmd eq "off")
  {
	# выключение и остановка сервиса
	eval {`sudo systemctl stop ssh 2>&1`;};
	eval {`sudo systemctl disable ssh 2>&1`;};
	
	# если осталась активная сессия - принудительно разрываем ее
	eval {`sudo pkill sshd 2>&1`;};
  }

return;

}

# --------------------------------------------------------------------------------

# функция проверяет работает ли wifi адаптер
# ничего не получает
# если wifi адаптер работает то возвращает 1 если не работает или ошибка то 0  

sub check_wifi_adapter_is_working {

# читаем список доступных устройств
my @dev_list = `sudo nmcli -t --colors no --get-values TYPE dev status 2>&1`;

# убираем символ возврата из каждой строки массива
chomp @dev_list;

# цикл по всем найденным устройствам 
foreach my $string (@dev_list)
       {
		# преобразуем строку в кодировку 1251
		$string = encode('Windows-1251', $string);		
		
		if ($string eq "wifi")
		  {
			return 1;
		  }
	   }

return 0;

}

# --------------------------------------------------------------------------------

# функция получает MAC адрес ethernet адаптера (разделители сегментов - двоеточия)
# получает тип соединения: wifi или ethernet
# в случае ошибки возвращает пусто  

sub get_network_adapter_mac_address {

# читаем тип адаптера
my $adapter_type = @_[0];

# проверяем правильность получения типа адаптера
if ($adapter_type ne "ethernet" and $adapter_type ne "wifi")
  {
	return "";
  }

# читаем список доступных устройств
my @dev_list = `sudo nmcli -t --colors no --get-values DEVICE,TYPE dev 2>&1`;

# убираем символ возврата из каждой строки массива
chomp @dev_list;

# имя интерфейса ethernet
my $interface_name_found = "";

# цикл по всем найденным устройствам 
foreach my $string (@dev_list)
       {
		# преобразуем строку в кодировку 1251
		$string = encode('Windows-1251', $string);		
		
		my ($interface_name, $interface_type) = split(/:/, $string);
		
		# ищем имя ethernet интерфейса
		if ($interface_type eq $adapter_type)
		  {
			# получаем имя интерфейса ethernet
			$interface_name_found = $interface_name;
			
			# сразу выходим из цикла
			last;
		  }
	   }

# если имя интерфейса не пустое то пытаемся получить его mac адрес
if ($interface_name_found ne "")
  {
	# на всякий случай экранируем имя интерфейса
	$interface_name_found = &escape_bash($interface_name_found);
	
	# пытаемся прочитать MAC адрес интерфейса
	my $retVal = `sudo nmcli -t --fields GENERAL.HWADDR dev show $interface_name_found 2>&1`;


	# убираем символы конца строки
	chomp $retVal;
	
	# на всякий случай преобразуем возвращаемый текст в кодировку 1251
	$retVal = encode('Windows-1251', $retVal);

	# проверяем формат полученного текста на наличие мак адреса	
	if ($retVal =~ /^GENERAL\.HWADDR:((?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2})$/)
	  {
		# проверяем валидный но пустой мак
		if ($1 eq "00:00:00:00:00:00")
		  {
			return "";
		  }
		else
		  {
			return $1;
		  }
	  }
  }

return "";

}

# --------------------------------------------------------------------------------

# функция возвращает количество параметров отправляемых на narodmon = строк в таблице narodmon 
# если ошибка - возвращает пусто.

sub get_number_of_narodmon_params{

my $this_sql_error = 0;
my $params_cnt = "";

my $sth = $dbh->prepare("SELECT COUNT(*) FROM narodmon") or $this_sql_error=1;
$sth->execute() or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
    $params_cnt = $row[0];
    $sth->finish();
  }

return $params_cnt;

}

# --------------------------------------------------------------------------------

# функция возвращает значение параметра для передачи на narodmon
# получает значение параметра и выбранную позицию параметра (значение позиции параметра 0 или пусто означает что значение выбирается целиком)  
# если значение позиции - цифра, то полученное значение параметра разбивается по символу ";" и выбирается компонент с позицией цифра-1 т.к. нумерация начинается с 0   

sub prepare_narodmon_param_value {

# чтение входных параметров
my $param_value = @_[0];
my $value_position = @_[1];

# убираем двойные кавычки
$param_value =~ s/"+//g;

# убираем одинарную кавычку
$param_value =~ s/'+//g;	

# убираем знаки <>
$param_value =~ s/<//g;
$param_value =~ s/>//g;

if ($value_position eq "" or $value_position == 0)
  {
	return $param_value;
  }
elsif ($value_position =~/^[0-9]{1}$/)
  {
	$value_position = $value_position-1;
	my $value_to_return = (split(/;/, $param_value))[$value_position];
	
	return $value_to_return
  }

return "";

}

# --------------------------------------------------------------------------------

# функция создает формат вывода температуры до одной десятой и попутно округляет полученное значение.
# получает число и возвращает число

sub format_temperature {

my $this_temp = @_[0];	
	
# обходим round to even это когда на конце .x5 округляется не в большую сторону а до четного
 if ($this_temp =~/^(-|)[0-9]{1,3}\.[0-9]50*$/)
	 {
		my $is_minus = $1;
		
		if ($is_minus eq "-")
		  {
		    $this_temp = $this_temp-0.01; 
		  }
		else
		  {
		    $this_temp = $this_temp+0.01; 
		  }
	 }

$this_temp = sprintf("%.1f",$this_temp);

return $this_temp;

}

# --------------------------------------------------------------------------------

# функция получает на входе полный пакет состояния датчика температуры котла.
# если показания отсутсвуют или статус датчика не OK то выводит --

sub prepare_heater_forward_return_temp {

my $this_line_temp = @_[0];	

# убираем символы конца строки
chomp $this_line_temp;

# если последний сегмент в показаниях температуры (статус датчика) = 0 (датчик ОК) то показания можно выводить
if ($this_line_temp =~/;0$/)
  {
	$this_line_temp = &prepare_narodmon_param_value($this_line_temp, 1);
	$this_line_temp = &format_temperature($this_line_temp);
  }
else
  {
	$this_line_temp = "--";
  }

return $this_line_temp;

}

# --------------------------------------------------------------------------------

# функция под номером 1 для обработки значения параметра, передаваемого на narodmon 
# получает цифровое значение, округляет его до десятых и возвращает
# если передано не цифоровое значение, то возвращает значение не меняя его

sub narodmon_prc_function_1 {

my $this_value = @_[0];

# проверяем формат полученного значения
if ($this_value =~/^(-|)[0-9]+(\.[0-9]+|)$/)
  {
	$this_value = &format_temperature($this_value);
  }

return $this_value;

}
 
# --------------------------------------------------------------------------------

# функция проверяет наличие ebus адаптера подключенного к мини-пк и наличие сигнала в шине ebus
# возвращает два параметра: подключен ли адаптер (yes|no), обнаружен ли сигнал в шине (yes|no)
# в случае ошибки оба парметра возвращаются пустыми 

sub check_ebus_adapter_present_connected_to_ebus {

my $ebus_adapter_present = "";
my $ebus_signal_ackquired = "";

# читаем статус ebusd
my @status_text = split(/\x{0a}/, &ebusctl("i"));

# цикл по строкам ответа (определяем подключен ли адаптер)
foreach my $string (@status_text)
       {
		# ищем строку начинающуюся с device
		if ($string =~ /^device: .+$/)
		  {
			$ebus_adapter_present = "yes";
			
			# если адаптер не подключен (в конце строки надпись " invalid")
			if ($string =~ /^device: .+ invalid$/)			
			  {
				$ebus_adapter_present = "no";
			  }
			last;
		  }
	   }

# цикл по строкам ответа (проверяем сигнал в шине)
foreach my $string (@status_text)
       {
		# ищем строку начинающуюся с signal
		if ($string =~ /^signal: acquired/)
		  {
			$ebus_signal_ackquired = "yes";
			last;
		  }

		# ищем строку начинающуюся с signal
		if ($string =~ /^signal: no signal/)
		  {
			$ebus_signal_ackquired = "no";
			last;
		  }
	   }

return $ebus_adapter_present, $ebus_signal_ackquired;

}

# --------------------------------------------------------------------------------

# функция читает состояние 5 входов USB GPIO устройства и возвращет его как строку из 5 цифр (1 или 0) где 1 - вход разомкнут, 0 - вход замкнут
# на входе получает номер порта устройства (устройство опознается в системе как /dev/ttyACM*, где вместо * подставляется номер порта устройства) 
# в случае возникновения ошибки возвращает пусто 

sub read_usb_gpio_inputs{

# читаем номер порта
my $port_number = @_[0];

# если номер порта - не число то сразу ошибка
if ($port_number !~ /^[0-9]{1,2}$/)
  {
    return "";
  }

# абсолютный путь к python - скрипту на питоне для чтения порта
my $python_script_path = $webserver_root_dir."cgi-bin/scripts/gpio.py";

# пытаемся прочитать состояние входом (используется python скрипт, скрипт получает номер порта в качестве параметра)
my $inputs_status = `sudo python3 $python_script_path $port_number 2>&1`;

# проверяем формат ответа (правильный формат успешного ответа "~A11111")
if ($inputs_status =~/^~A((?:0|1){5})$/)
  {
	# возвращаем первую найденную группу в регулярном выражении - строку из 5 бинарных значений
	return $1;
  }

return "";

}

# --------------------------------------------------------------------------------

# функция возвращает состояние входа GPIO устройства
# получает состояние 5 входов USB GPIO устройства и номер входа (6-10) - так как обозначено на плате самого устройства
# в случае неправильного входного формата возвращает пусто 

sub extract_gpio_input_state{

# читаем входные параметры
my $gpio_state = @_[0];
my $gpio_pin   = @_[1];

# сразу проверяем формат состояния и номер входа - если ошибка то возвращаем пусто
if ($gpio_state !~ /^(0|1){5}$/ or $gpio_pin !~ /^(6|7|8|9|10)$/)
  {
    return "";
  }

# пересчитываем номер вывода в позицию вывода состояния 
$gpio_pin = ($gpio_pin*1) - 6;

# получение состояние входа
my $pin_state = substr($gpio_state,$gpio_pin,1);

return $pin_state;

}

# --------------------------------------------------------------------------------

# функция создает HTML состояния входов GPIO устройства
# получает номер порта ttyACM устройства и имя файла html-шаблона
# третьим параметром (необязательным) получает флаг ("show_active_enabled_actions") необходимости вывода названия РАЗРЕШЕННЫХ действий для активных входов
# в случае неправильного формата входных данных возвращает пусто 

sub generate_gpio_inputs_state_html{

# читаем адрес порта
my $port_number = @_[0];

# читаем имя файла html-шаблона
my $template_file = @_[1];

# читаем флаг необходимости вывода названия РАЗРЕШЕННЫХ действий для активных входов
my $show_active_enabled_actions = @_[2];

# проверяем формат входных параметров
if ($template_file !~/^\S+\.html$/ or $port_number !~/^[0-9]{1,2}$/)
  {
	return "";
  }

# читаем состояние входов
my $current_input_states = &read_usb_gpio_inputs($port_number);

# инициализируем html состояния входов и активные назначенные действия
local $inputs_html_status = "";
local $inputs_actions_info = "";

# в цикле считываем состояния входов
for (my $input_num = 6; $input_num <= 10; $input_num+=1)
  {
	# по умолчанию - выставляем цвет ошибки чтения
	my $color_status = "error";
	
	my $this_pin_status = &extract_gpio_input_state($current_input_states,$input_num);
	
	# если вход разомкнут (логическая 1)
	if ($this_pin_status eq "1")
	  {
		$color_status = "night";
	  }
	elsif ($this_pin_status eq "0") # если вход замкнут (логический 0)
	  {
		$color_status = "day";

		# если необходимо вывести названия для разрешенных активных действий 
		if ($show_active_enabled_actions eq "show_active_enabled_actions")
		  {
			$inputs_actions_info = $inputs_actions_info.&get_enabled_action_name($input_num);
		  }

	  }
	
	# добавляем изображение с состоянием входа
	$inputs_html_status = $inputs_html_status."<img src='/i/".$color_status.".png' width='14' height='14'>&nbsp;";
  }

# выводим состояние входов
my $inputs_html = join("",&ssi_include($page_templates_dir.$template_file));

return $inputs_html;

}

# --------------------------------------------------------------------------------

# функция получает номер входа и если для этого входа разрешено действие - то возвращает его название.
# в случае ошибки возвращает пусто

sub get_enabled_action_name {

# читаем номер входа
my $input_number = @_[0];

my $prc_action_name ="";

# инициализируем флаг ошибки
my $this_sql_error = 0;

# получаем номер действия для входа (только если действие разрешено) 
my $sth = $dbh->prepare("SELECT prcfnid FROM extcontact WHERE input_number=?1 AND enabled=1") or $this_sql_error=1;
$sth->execute($input_number) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
	my @row = $sth->fetchrow_array();
	my $prcfnid = $row[0];

	$prc_action_name = $ext_contact_action_nametext{$prcfnid};

	$sth->finish();
  }

if ($prc_action_name eq "")
  {
	return "";
  }
	
return $input_number." - ".$prc_action_name."<br>";

}

# --------------------------------------------------------------------------------

# функция читает настройки действия для заданного входа
# получает номер входа, имя опции и возвращает значение, если опция не найдена или ее значение пусто то возвращает "novalue", в случае ошибки возвращает пусто

sub read_action_settings_for_input{

my $input_num = @_[0];
my $option_name = @_[1];

my $option_value = "";

if ($option_name eq "" or $input_num !~/^[0-9]{1,2}$/)
  {
	return "";
  }

my $this_sql_error=0;

my $sth = $dbh->prepare("SELECT optvalue FROM prcfnstor WHERE input_number=?1 AND LOWER(optname) = LOWER(?2)") or $this_sql_error=1;
$sth->execute($input_num, $option_name) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
	$option_value =$row[0];
	$sth->finish();

	if ($option_value eq "")
	  {
		$option_value = "novalue"
	  }
  }

return $option_value;

}

# --------------------------------------------------------------------------------

# функция получает id действия и если для этого входа разрешено это действие - то возвращает номер входа
# в случае ошибки возвращает пусто

sub get_input_num_for_enabled_action_funcid {

# читаем номер входа
my $funcid = @_[0];

my $input_number="";

# инициализируем флаг ошибки
my $this_sql_error = 0;

# получаем номер входа для действия(только если действие разрешено) 
my $sth = $dbh->prepare("SELECT input_number FROM extcontact WHERE prcfnid=?1 AND enabled=1") or $this_sql_error=1;
$sth->execute($funcid) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
	my @row = $sth->fetchrow_array();
	$input_number = $row[0];

	$sth->finish();
  }

return $input_number;

}

# --------------------------------------------------------------------------------

# функция возвращает состояние (0 или 1) входа GPIO устройства для которого назначено действие с переданным id
# получает id действия
# в случае ошибки возвращает пусто 

sub read_control_contact_state_by_prcfnid {

# читаем входные параметры
my $fnid = @_[0];

# читаем номер порта gpio адаптера (если есть - то управление при помощи внешнего контакта включено)
my $port_number = &read_notifications_option("usb_gpio_extender_port_number");

# проверяем формат входных параметров
if ($port_number !~/^[0-9]{1,2}$/ or $fnid !~/^[0-9]{1,2}$/)
  {
	return "";
  }

# читаем состояние входов
my $current_input_states = &read_usb_gpio_inputs($port_number);

# получаем номер вывода, для которого назначено действие c соответствующим id
my $input_num = &get_input_num_for_enabled_action_funcid($fnid);

# читаем состояние входа
my $this_pin_status = &extract_gpio_input_state($current_input_states,$input_num);

return $this_pin_status;

}

# --------------------------------------------------------------------------------

# функция обеспечивает авторизацию пользователей в системе и начальную смену пароля
# все действия производит внутри себя - ничего не возвращает

sub run_action_login {

# подключаем нужные стандартные модули
use Digest::HMAC_MD5 qw(hmac_md5_hex);

# сначала проверяем есть ли в БД пользователь с именем по умолчанию
# если есть - значит пароль этого пользователя был изменен и можно переходить к стандартной процедуре аутентификации
# в противном случае - выполняем ветку с созданием пользователя и назначения ему пароля

if (&get_userid_by_username($default_user) ne "")
  {
    # инициализируем сообщение об ошибках
    $err_message="";

    # проверяем формат имени пользователя и пароля
    if ($query->param('username') ne "")
      {
        if ($query->param('username') =~/^[A-Za-z0-9_]{$min_username_length,$max_username_length}$/)
          {
            if ($query->param('password') =~/^[A-Za-z0-9]{$min_pwd_length,$max_pwd_length}$/)     
              {
                # проверяем совпадение пароля для данного имени пользовтаеля и если ок выставляем cookie

                # получаем id пользователя по его имени 
                $CUID = &get_userid_by_username(scalar $query->param('username'));

                # сравниваем присланный пароль с паролем из БД
                if ($query->param('password') eq (&get_userdetails_by_userid($CUID))[1])
                  {

                    # создаем и записываем рандомный token ссессии в БД
                    my $session_token = &generate_rnd_string(16);

                    my $this_sql_error=0;
          
					my $sth = $dbh->do("UPDATE users SET token = ? WHERE userid = ?", undef, $session_token, $CUID) or $this_sql_error = 1;

                    # если добавление токена прошло успешно 
                    if ($this_sql_error == 0 and $sth > 0)
                      {
                        # вычисляем hmac md5 для cookie
                        my $utn = hmac_md5_hex($ENV{'HTTP_USER_AGENT'}.$session_token."extra_text");

                        # формируем значения cookie
                        $cookie_text = "UTN=".$CUID.".".&generate_rnd_hex_string(8).$utn.&generate_rnd_hex_string(16);

                        # проводим все действия как в основном скрипте для подготовки пользовательского интерфейса 

                        # получаем уровень доступа залогиневшегося пользователя
                        $permissions_level = (&get_userdetails_by_userid($CUID))[3];

                        # если уровень доступа не определен то аварийно завершаем программу
                        if ($permissions_level !~/^[0-9]{1}$/)  
                          {
                            # показываем страницу ошибки БД            
                            &show_page($page_templates_dir."sql_error.html");
                          }
                        else # получен действительный код уровня доступа
                          { 
                             # в исполняемых действиях может использоваться переменная $this_execute
                             $this_execute = &get_default_execute;
							
							 # инициализируем js код pageloader 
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
                        
						# отключаемся от MySQL
                        &sql_disconnect;

                        exit;

                       }
                     else
                       {
                         $err_message="ошибка записи токена сессии"; 
                       }  

                  }
                 else
                  {
                    sleep(2);
					$err_message="неверное имя пользователя или пароль"; 
                  }
              }
            else
              {
                $err_message="неверный формат пароля";
              }
          }
        else
          {
            $err_message="неверный формат имени пользователя";
          }
      }

    # выводим страницу авторизации
    &show_page($page_templates_dir."login.html");

  }
else 
  {
    # если запрошена процедура установки пароля то необходимо проверить все требуемые данные 
    if ($this_todo eq "changedefpwd")
      {
        # инициализируем сообщение об ошибках
        $err_message="";
       
        # проверяем длину нового пароля
        if (length($query->param('newpassword')) < $min_pwd_length or length($query->param('newpassword')) > $max_pwd_length)
          {
            $err_message="недопустимый размер пароля";
          }
        # проверяем формат нового пароля
        elsif ($query->param('newpassword') =~/[^A-Za-z0-9]+/)
          {
            $err_message="пароль содержит недопустимые символы";
          }
        # проверяем чтобы проверочное значение нового пароля совпадало с основным
        elsif ($query->param('newpassword') ne $query->param('newpasswordcheck'))
          {
            $err_message="введенные пароли не совпадают";
          }

        # если сообщение об ошибке пустое то добавляем новый пароль в БД, а если нет - то повторно выводим экран с полями для смены пароля + диагностика
        if ($err_message eq "")
          {
            # добавляем пользователя по умолчанию в БД

            my $this_sql_error=0;
            my $set_password = $query->param('newpassword');
            my $this_usertag = &generate_rnd_string(32);
            			
			my $sth = $dbh->do("INSERT INTO users (username, password, token, permissions, usertag) SELECT ?, ?, '', 2, ? WHERE NOT EXISTS (SELECT 1 FROM users WHERE LOWER(username) = LOWER(?))", undef, $default_user, $set_password, $this_usertag, $default_user) or $this_sql_error = 1;

            # если добавление прошло успешно 
            if ($this_sql_error == 0 and $sth > 0)
              {
                # генерируем ключ для восстановления пароля
                $password_recover_key = uc(hmac_md5_hex($this_usertag.$set_password));

                # выводим страницу о возможности входа
                &show_page($page_templates_dir."setpwd_success.html");

				# пытаемся создать ключ активации процедуры восстановления кода
        		if (&get_recovery_key eq "")
				  {
					# создаем код активации 
					&generate_recovery_key;
				  }

                # отключаемся от БД
                &sql_disconnect;

                exit;
              }
            else
              {
                $err_message="ошибка при добавлении данных в БД"; 
              }

          }
      }

    # выводим страницу с полями для установки пароля для пользователя по умолчанию
    &show_page($page_templates_dir."setpwd.html");

  }

return;
	
}

# --------------------------------------------------------------------------------

# функция обеспечивает выход пользователя из системы
# весь код выполняется внутри - ничего не возвращает

sub run_action_logout {
	
# создаем и записываем рандомный token ссессии в БД для текущего пользователя что приводит к провалу проверки его cookie на валиднось = выход из системы
my $session_token = &generate_rnd_string(16);

my $this_sql_error=0;

my $sth = $dbh->do("UPDATE users SET token = ? WHERE userid = ?", undef, $session_token, $CUID) or $this_sql_error = 1;

# если обновление токена прошло успешно 
if ($this_sql_error == 0 and $sth > 0)
  {
    # показываем страницу входа               
    &show_page($page_templates_dir."login.html");
  }
else
  {
    # показываем страницу ошибки БД            
    &show_page($page_templates_dir."sql_error.html");
  }  

return;

}


# --------------------------------------------------------------------------------

# функция обеспечивающая восстановление пароля пользователя по умолчанию
# весь код выполняется внутри - ничего не возвращает

sub run_action_recoverpwd {

# проверяем есть ли в системе пользователь по умолчанию - если нет то запускаем login (а он инициирует создание пользователя по умолчанию)
my $default_user_id = &get_userid_by_username($default_user);

if ($default_user_id ne "")
  {
    # получаем состояние ф-ции ручного восстановления
	my $hw_pwd_recovery = &read_notifications_option("hardware_pwd_recovery_enabled");	
	
	# если включена и запрашиватеся процедура физического восстановления пароля
	if ($hw_pwd_recovery eq "yes" and $this_todo eq "hwrecovery")
	  {
		# читаем состояние ebus - адаптера (первый параметр из двух)
		my $adapter_present = (&check_ebus_adapter_present_connected_to_ebus)[0];

		# инициализируем html управляющих элементов
		local $hw_controls = "<p class='errtext'><img src='/i/error.svg' height='12' width='12'> выполнение процедуры невозможно т.к. невозможно определить состояние подключения ebus адаптера</p>";

		# если определение подключения и отключения адаптера нормально работает
		if ($adapter_present ne "")
		  {
			# читаем значение подтверждающего токена из формы
			my $form_confirmation_token = lc($query->param('confirmation_token'));

			# читаем метку времени и значение токена из БД
			my ($stored_confirmation_token, $timestamp) = split(/_/, &read_notifications_option("hardware_pwd_recovery_token_timestamp"));	

			# техническая проверка временной метки в токене - если превышен максимальный интервал выполнения функции или временная метка в будущем то удаляем токен
			if ($timestamp ne "")
			  {
				# получаем разницу во времени в секундах
				my $delta_sec = (time()*1) - ($timestamp*1);
			  
				if ($delta_sec < 0 or $delta_sec > ($max_hw_pwd_recovery_duration_min*60))
				  {
					# удаляем токен
					$dbh->do("DELETE FROM notifications WHERE optname = 'hardware_pwd_recovery_token_timestamp'");

					# делаем переменную пустой (как бы эмулируем перечитывание базы)
					$stored_confirmation_token = "";
				  }
			  }

			# инициализируем html инструкций системы
			local $system_instructions = "<p><strong>Процедура уже выполняется</strong> (макимальное время выполнения $max_hw_pwd_recovery_duration_min мин.). После окончания можно запустить процедуру заново. Нажмите кнопку [обновить] для проверки текущего состояния.</p>";

			# различные действия в зависимости от наличия / отсутствия токена в БД

			# в БД есть не истекший токен
			if ($stored_confirmation_token ne "")
			  {
				# если адаптер не обнаружен то делаем еще одну попытку через 3 сек (слишком быстро нажали кнопку после физического подключения адаптера)
				if ($adapter_present eq "no")
				  {
					sleep 3;
					$adapter_present = (&check_ebus_adapter_present_connected_to_ebus)[0];
				  }
				
				# адаптер подключен и происходит проверка токена из формы (только если токен не пустой)
				if ($adapter_present eq "yes" and $form_confirmation_token ne "") 
				  {
					# проверяем совпадение токенов и то что время прошедшее от момента обнаружения отключения адаптера(= время создания токена) до момента включения не превышает 30 сек.
					if ($form_confirmation_token eq $stored_confirmation_token and ((time()*1) - ($timestamp*1)) < 30 and (time()*1) > ($timestamp*1))
					  {
						# удаляем токен (ошибки не проверяем)
						$dbh->do("DELETE FROM notifications WHERE optname = 'hardware_pwd_recovery_token_timestamp'");

						# получаем текущий пароль пользователя по умолчанию
						local $this_pwd = (&get_userdetails_by_userid($default_user_id))[1]; 
						
						# выводим страницу с именем пользователя и паролем
						&show_page($page_templates_dir."recoverpwd_success.html");

						# отключаемся от БД
						&sql_disconnect;

						# завершаем скрипт
						exit;
					  }
					else # токены не совпали или время истекло
					  {
						$system_instructions = "<p><strong>Процедура восстановления прошла неудачно!</strong> Дождитесь истечения времени отпущенного на данную процедуру (макимальное время ожидания $max_hw_pwd_recovery_duration_min мин.), после чего можно запустить процедуру заново. Нажмите кнопку [обновить] для проверки текущего состояния.</p>";
					  }
				  }
				elsif ($adapter_present eq "no" and $form_confirmation_token eq $stored_confirmation_token)
				  {
					$system_instructions = "<p><strong>Адаптер должен быть подключен, но он не был обнаружен! Процедура восстановления прошла неудачно!</strong> Дождитесь истечения времени отпущенного на данную процедуру (макимальное время ожидания $max_hw_pwd_recovery_duration_min мин.), после чего можно запустить процедуру заново. Нажмите кнопку [обновить] для проверки текущего состояния.</p>";
				  }
			  }
			else # токена в БД нет
			  {
				if ($adapter_present eq "yes") # адаптер подключен: действие = вывод страницы с сообщением что нужно отключить адаптер
				  {
					$system_instructions = "<p>Для начала процедуры необходимо отключить ebus адаптер от мини-пк. Вытащите USB разъем адаптера из мини-пк <strong>и только затем</strong> нажимайте кнопку [обновить].</p>";
				  }
				elsif($adapter_present eq "no") # адаптер отключен: действие = запись токена и вывод страницы на проверку подключения адаптера 
				  {
					# получаем текущее время и создаем случайный токен
                    my $generated_token = &generate_rnd_string(28);
					my $generated_token_timestamp = $generated_token."_".time();
										
					# запись токена в БД если успешно то выставляем поле формы
					
					# флаг ошибки SQL
					my $sql_error = 0;
					
					# добавляем или обновляем токен
					$dbh->do("INSERT OR REPLACE INTO notifications (optname, optvalue) VALUES ('hardware_pwd_recovery_token_timestamp', ?)", undef, $generated_token_timestamp) or $sql_error = 1;

		
					if ($sql_error == 0)
					  {
						$system_instructions = "<input type='hidden' name='confirmation_token' value='$generated_token'>\n<p>Подключите ebus адаптер к мини-пк, <strong>подождите 5 секунд</strong> и <strong>затем в течении не более 25 секунд</strong> нажмите кнопку [обновить].</p>";
					  }
					else
					  {
						$system_instructions = "<p class='errtext'><img src='/i/error.svg' height='12' width='12'> выполнение процедуры невозможно т.к. произошла ошибка записи разрешающего токена в БД</p>";
					  }
				  }
			  }

			# формируем управляющую страницу
			$hw_controls = join("",&ssi_include($page_templates_dir."hwrecoverpwd_controls.html")); 
		  }

		# выводим страницу физического восстановления пароля
		&show_page($page_templates_dir."hwrecoverpwd.html");
 	  }
	else # режим физического восстановления не включен или включен но не запрошен
	  {
		# получаем ключ восстановления
		my $this_recoverycode = lc($query->param('recoverycode'));

		# убираем все кроме hex символов
		$this_recoverycode =~ s/[^a-f0-9]+//gi;

		if ($this_todo eq "hereisthekey" and $this_recoverycode ne "")
		  {
			# подключаем нужные стандартные модули
			use Digest::HMAC_MD5 qw(hmac_md5_hex);

			# получаем пароль и токен пользователя (1 и 4 элемент массива возвр. процедурой чтения из ДБ)
			(undef,$this_pwd,undef,undef,$this_usertag) = &get_userdetails_by_userid($default_user_id); 

			# заново генерируем ключ для восстановления
			my $generated_password_recovery_code = hmac_md5_hex($this_usertag.$this_pwd);

			# сравниваем сгенерированный ключ с полученным 
			if ($generated_password_recovery_code eq $this_recoverycode)
			  {
				 # выводим страницу с именем пользователя и паролем
				 &show_page($page_templates_dir."recoverpwd_success.html");

				 # отключаемся от БД
				 &sql_disconnect;

				 exit;
			  }
		  }

		# инициализируем ссылку на запуск процедуры физического восстановления пароля
		local $hardware_pwd_recovery_link = "";

		# если доступна опция физического восстановления пароля то выводим ссылку на ее запуск
		if ($hw_pwd_recovery eq "yes")
		  {
			$hardware_pwd_recovery_link = "<a href='/cgi-bin/webcontrol.cgi?exec=recoverpwd&todo=hwrecovery&rnd=$rnd'>доступна процедура физического восстановления пароля</a>";
		  }
	 
		# выводим страницу с полем для ввода ключа восстановления
		&show_page($page_templates_dir."recoverpwd.html");
	  }
  }
else
  {
    # т.к. нет такого пользователя то нечего сбрасывать
    &run_action_login; 

    # отключаемся от БД
    &sql_disconnect;

    exit;
  }

return;

}


# --------------------------------------------------------------------------------

# функция возвращает минимальный номер отопительной зоны из включенных пользователем в настройках 
# если ошибка - возвращает 0.

sub get_min_zone_number_selected_by_user{

my $min_zone_num = 1;
my $max_zone_num = 9;

my $this_sql_error = 0;
my $sth = $dbh->prepare("SELECT COUNT(optname) FROM regulator WHERE LOWER(optname) = LOWER(?1) AND LOWER(optvalue) = 'yes'") or $this_sql_error=1;

if ($this_sql_error == 1)
  {
	return 0;
  }

my $found = 0; 

while ($min_zone_num <= $max_zone_num)
  {
	# проверяем есть ли такая зона
	$sth->execute("z".$min_zone_num."_present") or $this_sql_error=1;
	
	if ($this_sql_error == 1)
	  {
		return 0;
	  }
	
	my @row = $sth->fetchrow_array();
	
	if ($row[0] eq "1")
	  {
		$found = $min_zone_num;
		last; 
	  }
	
	$min_zone_num +=1;
  }

$sth->finish();

if ($found > 0)
  {
	return $found;
  }

return 0;

}

# --------------------------------------------------------------------------------

# функция возвращает интервал запуска (в минутах) скрипта webcontrol 
# проверяющего ошибки системы и отправляющий уведомления, а также отправляющий статус ситемы по запросу 
# если ошибка - возвращает знак вопроса 

sub get_webcontrol_cron_time_period_minutes{

# значение интервала по умолчанию
my $interval = "?";

# читаем файл конфигурации в массив
my $success_open = 1;   

open(FILE, $webcontrol_crontab_file_path) or $success_open = 0;
binmode FILE;
my @fc = <FILE>; 
close FILE;   

# если файл прочитан успешно просматриваем массив
if ($success_open == 1)
  {
	# далее в цикле ищем рабочую строку с параметрами EBUSD
	foreach my $string (@fc)
		{
			# ищем по шаблону строку с параметрами EBUSD
			if ($string =~ /^\*\/([0-9]{1,2}) .*runbycron$/) 
			  {
				# если подходящая строка найдена то получаем интервал
				$interval = $1;	

				# строка найдена - выходим из цикла
				last;
			  }
		}
  }

return $interval;
}

# --------------------------------------------------------------------------------

# функция возвращает действие (пункт меню) по умолчанию
# никаких параметров не получает

sub get_default_execute{

# проверяем изменена ли настройка страницы по умолчанию и если да - то получаем новый пункт меню по умолчанию
# читается из многострадальной таблицы notification
my $this_default_execute = &read_notifications_option("default_execute");

# если настройка не изменена то возвращаем значение по умолчанию
if ($this_default_execute eq "")
  {
	return $default_execute;
  }

# возврат значения
return $this_default_execute;

} 

# --------------------------------------------------------------------------------

# функция читает парметры теплогенератора в каскаде
# получает условный адрес теплогенератора (2..8) 
# возвращает массив из трех значений: код состояния, температура подачи, температруа обратки
# в случае ошибки чтения индивидуального параметра возвращает "--" в качестве значения этого параметра 

sub read_cascade_heater_params{
	
# условный адрес теплогенератора
my $vr32_address = @_[0];

# инициализируем значения параметров
my $heater_status = ""; 
my $forward_line_temp = ""; 
my $return_line_temp = "";

# читаем код состояния
$heater_status = &return_empty_on_error(&ebusctl("read -f -n VR32adr".$vr32_address."Statenumber"));

# если ошибка чтения
if ($heater_status eq "")
  {
	$heater_status = "--"; 
  }
else
  {
	$heater_status =~s /\x{0a}//g;
  }

# читаем температуру подачи
$forward_line_temp = &prepare_heater_forward_return_temp(&return_empty_on_error(&ebusctl("read -f -n VR32adr".$vr32_address."FlowTemp")));

# читаем температуру обратки
$return_line_temp = &prepare_heater_forward_return_temp(&return_empty_on_error(&ebusctl("read -f -n VR32adr".$vr32_address."ReturnTemp")));

return ($heater_status, $forward_line_temp, $return_line_temp);

}

#-----------------------------------------------------------------------------------

# функция формирует HTML состояния для настроенных теплогенераторов в каскаде
# ничего не получает, в случае отсутствия настроенных теплогенераторов возвращает пусто 

sub generate_cascade_heaters_status_html{
	
my $result_html = "";

# организуем цикл по всем возможным условным адресам
for ($this_rel_addr = 2; $this_rel_addr <= 8; $this_rel_addr+=1)
  {
	# читаем тип теплогенератора из БД (если есть)
	my $heater_series_code = &read_regulator_option("cascade_heater_".$this_rel_addr);

	# если в БД уже есть тип теплогенератора (т.е. он настроен) или он опознан по шине то выводим html с его параметрами 
	if ($heater_series_code ne "") 
	  {
		# по умолчанию расшифровка отсутствует
		local $state_code_description = "Теплогенератор ".$this_rel_addr."\\nрасшифровка кода состояния отсутствует";

		# читаем параметры теплогенератора в каскаде
		local($heater_status, $forward_line_temp, $return_line_temp) = &read_cascade_heater_params($this_rel_addr);
		
		# если нет ошибки чтения статуса теплогенератора то можно выводить расшифровку
		if ($heater_status ne "" and $heater_status ne "--")
		  {
			# если артикул опознан и не является значением по умолчанию
			if ($heater_series_code ne "" and $heater_series_code ne "*supported")
			  {
				# получаем расшифровку кода состояния
				my $status_code_text_description = &get_heater_status_description_by_family_statuscode($heater_series_code, $heater_status);
				
				# если есть расшифровка кода
				if ($status_code_text_description ne "")
				  {
					# получаем код состояния
					$state_code_description = "Состояние теплогенератора ".$this_rel_addr.":\\nКод: S.".$heater_status."\\n".$status_code_text_description;
				  }		
			  }
		  }
		
		# добавляем строку с настройками / параметрами теплогенератора в каскаде
		$result_html = $result_html.join("",&ssi_include($page_templates_dir."params_cascade_string.html"));
	  }
  }

return $result_html;

}

#-----------------------------------------------------------------------------------

# функция формирует текст состояния телеграм бота для настроенных теплогенераторов в каскаде
# ничего не получает, в случае отсутствия настроенных теплогенераторов возвращает пусто 

sub generate_cascade_heaters_status_for_tlgbot{
	
my $result_text = "";

# организуем цикл по всем возможным условным адресам
for (my $this_rel_addr = 2; $this_rel_addr <= 8; $this_rel_addr+=1)
  {
	# читаем тип теплогенератора из БД (если есть)
	my $heater_series_code = &read_regulator_option("cascade_heater_".$this_rel_addr);

	# если в БД уже есть тип теплогенератора (т.е. он настроен) или он опознан по шине то выводим html с его параметрами 
	if ($heater_series_code ne "") 
	  {
		# добавляем заголовок
		$result_text = $result_text."<b>Теплогенератор $this_rel_addr</b> - <i>подкл. через VR32</i>\n"; 
		
		# читаем параметры теплогенератора в каскаде
		my($heater_status, $forward_line_temp, $return_line_temp) = &read_cascade_heater_params($this_rel_addr);

		# добавляем температуру подачи
		$result_text = $result_text."Подающая линия: ".$forward_line_temp."°C\n";

		# добавляем температуру обратки
		$result_text = $result_text."Обратная линия: ".$return_line_temp."°C\n";
		
		# по умолчанию расшифровка кода состояния отсутсвует
		my $state_code_description = "";
		
		# если нет ошибки чтения статуса теплогенератора то можно выводить расшифровку
		if ($heater_status ne "" and $heater_status ne "--")
		  {
			# если артикул опознан и не является значением по умолчанию
			if ($heater_series_code ne "" and $heater_series_code ne "*supported")
			  {
				# получаем расшифровку кода состояния
				my $status_code_text_description = &get_heater_status_description_by_family_statuscode($heater_series_code, $heater_status);
				
				# если есть расшифровка кода
				if ($status_code_text_description ne "")
				  {
					# выводим расшифровку кода состояния
					$state_code_description = " - <i>".$status_code_text_description."</i>";
				  }	
			  }
		  }
		# добавляем чтение состояния теплогенератора (с расшифровкой)
		$result_text = $result_text."Состояние теплогенератора: S.".$heater_status.$state_code_description."\n\n";
	  }
  }

return $result_text;

}

#-----------------------------------------------------------------------------------

# функция возвращает описание кода ошибки
# получает код семейства и код ошибки
# в случае ошибки или отсутствия описания возвращает пусто

sub get_heater_error_description_by_family_errcode{

my $heater_series_code = @_[0];
my $error_code = @_[1];

# если один из параметров пуст сразу выходим
if ($error_code eq "" or $heater_series_code !~ /^[a-zA-Z0-9_-]+$/)
  {
	return "";
  }

# очищаем хэш кодов ошибок
local %error_codes = ();

# подключаем файл с кодами состояния котла
eval {do $webserver_root_dir."cgi-bin/db/".$heater_series_code."_errcodes.cgi";};

if ($error_codes{($error_code*1)} ne "")
  {
	my $result = $error_codes{($error_code*1)};

	return $result;
  }

return "";

}


#-----------------------------------------------------------------------------------

# функция возвращает описание кода состояния
# получает код семейства и код состояния
# в случае ошибки или отсутствия описания возвращает пусто

sub get_heater_status_description_by_family_statuscode{

my $heater_series_code = @_[0];
my $status_code = @_[1];

# если один из параметров пуст сразу выходим
if ($status_code eq "" or $heater_series_code !~ /^[a-zA-Z0-9_-]+$/)
  {
	return "";
  }

# очищаем хэш кодов состояния
local %status_codes = ();

# подключаем файл с кодами состояния котла
eval {do $webserver_root_dir."cgi-bin/db/".$heater_series_code."_statuscodes.cgi";};

if ($status_codes{($status_code*1)} ne "")
  {
	my $result = $status_codes{($status_code*1)};
	
	return $result;
  }

return "";

}

#-----------------------------------------------------------------------------------

# функция читает текущий статус ошибки теплогенератора в каскаде и возвращает код ошибки или сообщение
# если ошибок нет то возвращает "ok"
# если получен код ошибки то возвращет его
# если ошибка при выполнении то возвращает ""

sub read_cascade_heater_error_status {

# чтение входных параметров
my $cascade_heater_address = @_[0];

# если адрес теплогенератора не цифра то выходим
if ($cascade_heater_address !~/^[0-9]{1}$/)
  {
	return "";
  }

# читаем текущий статус ошибки теплогенератора в каскаде 
my $err_status = &return_empty_on_error(&ebusctl("read -f -n VR32adr".$cascade_heater_address."currenterror"));

# убирем возврат строки
$err_status =~s /\x{0a}//g;

# если ошибка то сразу возвращаем пусто
if ($err_status eq "")
  {
	return "";
  }

# читаем ошибку - первый элемент в строке 
my $err_number = (split(/;/, $err_status))[0];

# если ошибок нет то возвращаем ok
if ($err_number eq "-")
  {
	return "ok";
  }
elsif ($err_number =~/^[0-9]+$/)
  {
	return $err_number;
  }

return "";
 
}

# --------------------------------------------------------------------------------

# функция формируем ссылку на изменение значения параметра контура 
# получает имя и значение параметра, возвращает ссылку на редактирование, в случае ошибки исходное значение параметра 

sub generate_param_edit_link {

# подключаем  модуль для кодирования в методе get
use URI::Escape;

# чтение входных параметров
my $this_paramname  = @_[0];
my $this_paramvalue = @_[1];

if ($this_paramname eq "" or $this_paramvalue eq "--" or $this_paramvalue eq "")
  {
	return $this_paramvalue;
  }

# убираем "-с " из имени регулятора
my $this_regulator_busname = $regulator_busname;

$this_regulator_busname =~ s/^-c //g;

# формируем строку изменяемого параметра для метода get
my $paramtochange_uri = uri_escape($this_regulator_busname.";".$this_paramname);

return "<a href='/cgi-bin/webcontrol.cgi?exec=settings&todo=directparamchange&selectparam=$paramtochange_uri&rnd=$rnd'>".$this_paramvalue."</a>";

}

# --------------------------------------------------------------------------------

# функция создает html код строк выбора периода проверки уличной температуры для коррекции отопительной кривой
# если получает значение периода то помечает его как выбранное  

sub generate_run_period_options_html {

# чтение входных параметров
my $current_period = @_[0];

# флаг выключения функции (отсутствие периода)
my $function_off = "";
my $function_off_sign = "";


# если нет значения периода (проверка выключена) 
if ($current_period !~/^(1|2|3|4|6)$/)
  {
	$function_off = " selected";
	$function_off_sign = " - текущая настройка"; 
  }

my $options_html = "<option value=''".$function_off.">не проверять (функция выкл.)$function_off_sign</option>\n";

# инициализируем хэш названий периодов
my %options_names_hash = ();

# устанавливаем названия периодов
$options_names_hash{1} = "каждый час";
$options_names_hash{2} = "каждые 2 часа";
$options_names_hash{3} = "каждые 3 часа";
$options_names_hash{4} = "каждые 4 часа";
$options_names_hash{6} = "каждые 6 часов";

# формируем список периодов и проверяем не совпал ли он с переданным значением 
foreach my $tmp_period (sort { $a <=> $b } keys %options_names_hash)
  {
	my $selected = "";
	my $selected_sign = "";
	
	# если температура совпадает то выбираем значение
	if ($tmp_period == ($current_period*1))
	  {
		# добавляем в меню выбранные зоны
		$selected = " selected";
		$selected_sign = " - текущая настройка";
	  }
	# добавляем строку опций
	$options_html = $options_html.'<option value="'.$tmp_period.'"'.$selected.">".$options_names_hash{$tmp_period}.$selected_sign."</option>\n";
  }

return $options_html;

}

# --------------------------------------------------------------------------------

# функция создает html код строк выбора отопительной кривой
# если получает значение отопительной кривой то выбирает его  

sub generate_heat_curve_selection_html {

# чтение входных параметров
my $selected_heatcurve = @_[0];
my $show_selected_sign = @_[1];

my $options_html = "";
my $heatcurve = 10;
my $default_selected = " selected";

while ($heatcurve <= 400)
  {
	my $selected = "";
	my $selected_sign = "";
	
	# если температура совпадает то выбираем значение
	if ($heatcurve == ($selected_heatcurve*1))
	  {
		# выбираем
		$selected = " selected";
		
		if ($show_selected_sign == 1)
		  {
			# добавляем признак выделения
			$selected_sign = " - текущая";
		  }
		
		# снимаем флаг отсутствия 
		$default_selected = "";
	  }
	# добавляем строку опций
	$options_html = $options_html.'<option value="'.$heatcurve.'"'.$selected.">".sprintf("%.2f",($heatcurve/100)).$selected_sign."</option>\n";
	
	# увеличиваем температуру
	$heatcurve += 5;
  }

# добавляем пункт когда значение не выбрано 
$options_html = "<option value=''".$default_selected.">выберите значение</option>\n".$options_html;

return $options_html;

}

# --------------------------------------------------------------------------------

# функция создает html код строк выбора уличной температуры
# если получает значение уличной температуры то выбирает его  

sub generate_outside_temp_selection_html {

# чтение входных параметров
my $selected_temp = @_[0];
my $show_selected_sign = @_[1];

my $options_html = "";
my $outside_temp = -30;
my $default_selected = " selected";

while ($outside_temp <= 30)
  {
	my $selected = "";
	my $selected_sign = "";
	
	# если температура совпадает то выбираем значение
	if ($outside_temp == ($selected_temp*1) and $selected_temp =~ /^(|-)[0-9]{1,2}$/)
	  {
		# выбираем
		$selected = " selected";
		
		if ($show_selected_sign == 1)
		  {
			# добавляем признак выделения
			$selected_sign = " - текущая";
		  }
		# снимаем флаг отсутствия 
		$default_selected = "";
	  }
	# добавляем строку опций
	$options_html = $options_html.'<option value="'.$outside_temp.'"'.$selected.">".$outside_temp."°C".$selected_sign."</option>\n";
	
	# увеличиваем температуру
	$outside_temp += 1;
  }

# добавляем пункт когда значение не выбрано 
$options_html = "<option value=''".$default_selected.">выберите значение</option>\n".$options_html;

return $options_html;

}

# --------------------------------------------------------------------------------

# функция создает html код строк выбора номера контера
# если получает номер контура то выбирает его
# вторым параметром (опционально) передается текстовая строка с номерами контуров, которые нужно исключить из выпадающего списка

sub generate_hc_number_selection_html {

# чтение входных параметров
my $selected_hc = @_[0];
my $hc_set_list = @_[1];


my $options_html = "";
my $hc_number = 1;
my $default_selected = " selected";

while ($hc_number <= 9)
  {
	my $selected = "";
	
	# если температура совпадает то выбираем значение
	if ($hc_number == ($selected_hc*1) and $selected_hc =~ /^[0-9]{1}$/)
	  {
		# выбираем
		$selected = " selected";
				
		# снимаем флаг отсутствия 
		$default_selected = "";
	  }
	
	# создаем условие для поиска номера уже настроенного контура
	$pattern = qr/$hc_number/;
	
	# если условия для данного контура не добавлены - то выводим его в список выбора (для добавления)
	if ($hc_set_list !~/$pattern/)
	  {
		# добавляем строку опций
		$options_html = $options_html.'<option value="'.$hc_number.'"'.$selected.">".$hc_number."</option>\n";
	  }
	
	# увеличиваем номер контура
	$hc_number += 1;
  }

# добавляем пункт когда значение не выбрано 
$options_html = "<option value=''".$default_selected.">выберите контур</option>\n".$options_html;

return $options_html;

}

# --------------------------------------------------------------------------------

# функция читает условия смены отопительной кривой из соответствующей таблицы БД
# получает номер контура и возвращает список значении, в случае ошибки все элементы списка будут пусты
# список имеет следующий формат (кривая_1, температура_смены_кривой_1, кривая_2, температура_смены_кривой_2, кривая_3)

sub read_heat_curve_conditions_by_circuit_number{

# читаем номер контура
my $circuit_number = @_[0];

# инициализируем переменные
my $curve_1 = "";
my $curve_2 = "";
my $curve_3 = "";

my $t1 = "";
my $t2 = "";

# флаг ошибки
my $this_sql_error=0;

# читаем условия контура из БД
my $sth = $dbh->prepare("SELECT curve_1, t1, curve_2, t2, curve_3 FROM heatcurveautomation WHERE circuit_number=?1") or $this_sql_error=1;
$sth->execute($circuit_number) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
	$curve_1 = $row[0];
	$t1      = $row[1];
	$curve_2 = $row[2];
	$t2 	 = $row[3];
	$curve_3 = $row[4];

	$sth->finish();
  }

return ($curve_1, $t1, $curve_2, $t2, $curve_3);

}
 
# --------------------------------------------------------------------------------

# функция проверяет наличие условий для заданного контура, получает номер контура
# если условия есть то возвращает 1 
# если условий нет или ошибка - возвращает 0

sub check_hc_heatcurve_conditions_present{

my $this_hc_number = @_[0];

my $this_sql_error=0;
my $conditions_present=0;

if ($this_hc_number !~/^(1|2|3|4|5|6|7|8|9)$/) 
  {
   return 0;
  }

my $sth = $dbh->prepare("SELECT 1 FROM heatcurveautomation WHERE circuit_number = ?1") or $this_sql_error=1;
$sth->execute($this_hc_number) or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    my @row = $sth->fetchrow_array();
    if ($row[0] == 1) {$conditions_present = 1;}
    $sth->finish();
  }

return $conditions_present;

}

# --------------------------------------------------------------------------------

# функция обращается к API smspilot.ru и выполняет несколько действий 
# передаются: ключ_api(опционально) | команда | номер_телефона | текст_сообщения 
# набор требуемых параметров зависит от команды
# если ключ_api пустой то он читается внутри ф-ции
# доступны следующие команды:
# balance - проверка баланса (если вторым параметром передаются api ключ то он используется вместо ключа читаемого из БД)
# sendsms - отправка смс (вторым параметром передается номер телефона, третьим - текст сообщения), возвращает: статус отправки|баланс после отправки смс
# checkprice - определение стоимости смс на указанный номер (передается вторым параметром)
# возвращает два парметра: полезную нагрузку (сам ответ) и текст ошибки (если ошибки нет то параметр пуст) 

sub smspilot_api{

use URI::Escape;
use Encode;
use JSON::MaybeXS;

# читаем входные параметры
my $api_key = @_[0]; 
my $command = @_[1];
my $param2  = @_[2];
my $param3  = @_[3];

# инициализируем возвращаемые значения
my $payload = "";
my $err_text = "";

# инициализируем команду отправляемую в сервис
my $api_command = "";

if ($command !~/^(balance|sendsms|checkprice)$/)
  {
	return ("","неверная команда");
  }

# если ключ пустой или неправильный то читает его из БД
if ($api_key !~/^[A-Z0-9]{64}$/)
  {
	# читаем ключ API из БД
	$api_key = &read_notifications_option("sms_apikey");
  }

# еще раз проверяем формат api-ключа
if ($api_key !~/^[A-Z0-9]{64}$/)
  {
	return ("","неверный или пустой API-ключ");
  }

# проверка баланса
if ($command eq "balance")
  {
	$api_command = "balance=rur";
  }

# проверка стоимости смс (надо передать текст на 1 сообщение, отправки не происходит)
if ($command eq "checkprice")
  {
	$api_command = "send=test&to=".$param2."&cost=1";
  }


# отправка смс (надо передать текст сообщения)
if ($command eq "sendsms")
  {
	# перекодируем из кодировки 1251 в кодировку (UTF-8)  
	$param3 = decode('Windows-1251', $param3);
	
	# превращаем UTF-8 текст в URL encoded string
	$param3 = uri_escape_utf8($param3);
	
	$api_command = "send=".$param3."&to=".$param2;
  }


# формируем полую команду для api
$api_command = "https://smspilot.ru/api.php?".$api_command."&apikey=".$api_key."&format=json&r=44063";

# формируем и экранируем полный URL для безопасной передачи в shell
$api_command = &escape_bash($api_command);


# инициализируем ответ
my $json_reply = "";

# делаем запрос через wget
eval {$json_reply = `sudo wget -q --tries=2 --timeout=3 --no-check-certificate --output-document - $api_command 2>&1`;};

if ($json_reply eq "")
  {
	return ("","нет соединения с сервером");
  }

my $data_structure;

# превращаем json в структуру данных
eval {$data_structure = decode_json($json_reply);} or return ("","ошибка конвертации JSON"); 

# проверка наличия определенных ключей

# проверяем наличие ошибки
eval {$err_text = $data_structure->{error}{description_ru};};

# преобразуем возвращаемый текст в кодировку 1251
$err_text = encode('Windows-1251', $err_text);

# если ошибки нет - извлекаем полезные данные
if ($err_text eq "")
  {
	# проверка баланса
	if ($command eq "balance")
	  {
		eval {$payload = $data_structure->{balance};};
	  }

	# проверка стоимости смс
	if ($command eq "checkprice")
	  {
		eval {$payload = $data_structure->{cost};};
	  }

	# отправка смс
	if ($command eq "sendsms")
	  {
		eval {$payload = $data_structure->{send}[0]{status};};
		eval {$payload = $payload."|".$data_structure->{balance};};
	  }
  }

# на всякий случай ответ тоже преобразуем в кодировку 1251
$payload = encode('Windows-1251', $payload);

# возвращаем полученные данные
return ($payload,$err_text);

}
 
# --------------------------------------------------------------------------------

# Функция для защиты параметров от инжекции при передаче их в bash (оборачивает в одинарные кавычки и экранирует их же)
# получает строку и возвращает ее же но в одинарных кавычках. все одинарные кавычки внутри строки правильно экранируются

sub escape_bash {
    my $val = shift // '';
    # Заменяем ' на '"'"' и оборачиваем в ''
    $val =~ s/'/'"'"'/g;
    return "'$val'";
}

# --------------------------------------------------------------------------------

# Функция формирования текста СМС по шаблону (шаблон зашит внутри функции)
# получает набор параметров для вставки в шаблон, возвращает уже заполненный шаблон
# список параметров: год месяц число часы минуты состояние_ebus состояние_регулятора состояние_теплогенератора1 ... состояние_теплогенератора8

sub prepare_sms_text {

# читаем входные параметры
my @args = @_;

# адаптированный шаблон разрешенный к отправке на smspilot.ru    
my $template = "WEBCONTROL ____-__-__ __:__\nOK(+) ERROR(-)\nEbus _____\nRegulator ______\nTg1 ______\nTg2 ______\nTg3 ______\nTg4 ______\nTg5 ______\nTg6 ______\nTg7 ______\nTg8 _______";	

# Разбиваем шаблон на массив, сохраняя группы подчеркиваний в скобках (split с захватом)
my @parts = split(/(_+)/, $template);

my $result = "";

# цикл по частям массива
foreach my $part (@parts) 
  {
	if ($part =~ /^_/) 
	  {
		# Это плейсхолдер из подчеркиваний
		my $limit = length($part);
		my $val = shift(@args) // "";
		
		# Обрезаем данные до максимальной длины подчеркиваний
		$result .= substr($val, 0, $limit);
	  } 
	else
	  {
		# Это обычный текст (включая пробелы и \n)
		$result .= $part;
	  }
  }

return $result;
	
}

# --------------------------------------------------------------------------------

# функция формирует текст c пользовательскими параметрами для телеграм-бота
# внутри себя читает из БД имена устройств по шине (регулятор и теплогенератор 1)
# в случае ошибки возвращает пусто

sub generate_userparams_text_for_telegram {

use Encode;

# читаем circuitname теплогенератора
my $heater_circuitname = &read_regulator_option("heatercircuitname");

# доступ к настройке только если регулятор опознан
my $regulator_circuitname = &read_regulator_option("circuitname");

if ($heater_circuitname eq "" or $regulator_circuitname eq "")
  {
	return "";
  }

chomp($heater_circuitname);
chomp($regulator_circuitname);

# инициализируем хэш переводов 
local %param_translation = ();

# подключаем хэш с переводами параметров
eval {require $abs_location."/db/".$regulator_circuitname."_default_ebusd_paramnames_db.cgi";};

my $strings_text = "";
my $this_sql_error = 0;

# выводим весь список
my $limit = "";

# если мы в ознакомительном режиме то выводим только один параметр
if ($eval_limitation == 1)
  {
	$limit = " LIMIT 1";
  }

# флаг наличия пользовательских параметров
my $params_present = 0;

my $sth = $dbh->prepare("SELECT paramname, circuitname, translation FROM userparams ORDER BY position".$limit) or $this_sql_error=1;
$sth->execute() or $this_sql_error=1;

if ($this_sql_error == 0)
  {
    while(my @row = $sth->fetchrow_array())
	    {
			# выставляем флаг наличия параметров
			$params_present = 1;

			# получаем данные из БД
			my $this_paramname = $row[0];
			my $this_circuitname = $row[1];
			my $this_translation = $row[2];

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
			my $param_value="";
			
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
					if ($this_param_value =~/^1;.+;[0-9]+$/)
					  {
						my $br="";
						if ($param_value ne "") {$br = "\n";}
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
			else
			  {
				chomp($param_value);
			  }

			# затем тип параметра
			my @param_details = split(/,/,(&return_empty_on_error(&ebusctl("find -f -e -c $this_circuitname ".$this_paramname))));
			
			# извлекаем комментарий и тип параметра
			my $ebusd_comment = $param_details[3];
			my $param_type = $param_details[14];
			
			# выводим единицу измерения параметра в заисимости от его типа
			$param_value = $param_value." ".$param_unit{$param_type};
			
			# обрабатываем редкий случай примененя html в единицах измерения параметра
			$param_value =~ s/<sup>o<\/sup>/°/g;
			
			# убираем остальной html из значения параметра
			$param_value =~ s/</&lt;/g;
			$param_value =~ s/>/&gt;/g;
			
			# если перевод праметра не задан то выводим комментарий ebusd	
			my $this_comment = "";
			
			if ($this_translation eq "" and $ebusd_comment ne "")
			  {
				# заменяем символы, которые могут повредить вывод
				$ebusd_comment =~ s/</&lt;/g;
				$ebusd_comment =~ s/>/&gt;/g;
				
				$this_comment = "\n".$ebusd_comment;
			  }

			# если  расшифровки параметра нет то выводим его обозначение в ebusd 
			if ($this_translation eq "")
			  {
				$this_translation = $this_paramname;
			  }

			# тип устройства
			my $device_sign = ""; 
			
			if ($this_circuitname eq $regulator_circuitname)
			  {
				$device_sign = "\n<i>(регулятор)</i>";
			  }
			elsif ($this_circuitname eq $heater_circuitname)
			  {
				$device_sign = "\n<i>(теплогенератор)</i>";
			  }
			
			# добавляем параметр       
			$strings_text=$strings_text."<b>$this_translation</b>".$this_comment.$device_sign."\n".$param_value."\n\n";
		}
    
	$sth->finish();
  }

# если параметры есть то добавляем заголовок
if ($params_present == 1)
  {
	$strings_text = "\n<b>Пользовательские параметры:</b>\n\n".$strings_text;
  }

return $strings_text;

}
 
# --------------------------------------------------------------------------------
