
###########################################
#                                         #
#  Webcontrol config file             	  #
#  Copyright 2022-26 by Stanislav Didilev #
#                                      	  #
###########################################


#==================== конфигурация =========================

# [ВЕРСИЯ ПРОГРАММЫ И ОБНОВЛЕНИЕ]

# версия программы СТРОГО В ФОРМАТЕ ГГГГ.ММ.ДД !!!
$webcontrol_version = "2026.12.14";

# адрес по умолчанию для получению обновлений через интернет
$default_update_url = "https://disk.yandex.ru/d/rdZbEPWTJkDPvw";

# имя текстового файла содержащего информацию об обновлении
$update_data_file = "update.txt";

# имя текстового файла содержащего список изменений в программе
$changelog_file = "changelog.txt";


# [ОБЩИЕ НАСТРОЙКИ ДЛЯ ВСЕЙ СИСТЕМЫ]

# все относительные пути считаются от папки cgi-bin

# относительный путь к директории содержащей HTML шаблоны страниц - знак "/" в конце обязателен
$page_templates_dir="../html/page_templates/";

# относительный путь к папке где хранятся скрипты для каждой модели регулятора - знак "/" в конце обязателен
$regulator_cgi_dir ="./regulator/";

# абсолютный путь к корневой папке apache - знак "/" в конце обязателен
$webserver_root_dir = "/var/www/"; 

# путь к служебной папке системы - знак "/" в конце обязателен
$webcontrol_dir = $webserver_root_dir."webcontrol/"; 

# путь к папке для временных файлов webcontrol - знак "/" в конце обязателен
$webcontrol_tmp_dir = $webcontrol_dir."tmp/"; 

# путь к папке для файлов gpg необходимых для проверки цифровой подписи - знак "/" в конце обязателен
$webcontrol_gpg_dir = $webcontrol_dir."gpg/"; 

# путь к исполняемому файлу - источнику кода
$getcode_executable = $webserver_root_dir."cgi-bin/scripts/getcode";

# максимальный размер запроса к скрипту в килобайтах (должен быть чуть больше макс размера загружаемых файлов)
$max_request_size_kb = 1024*10;

# адрес (имя машины) и порт EBUSD к которому мы будем подключаться по tcp вместо использования ebusctl
$ebusd_servername = "localhost";
$ebusd_serverport = 8888;

# таймаут соединения (сек)
$ebusd_connection_timeout = 5;

# абсолютный путь к файлу crontab для webcontrol для запуска периодических действий
$webcontrol_crontab_file_path = "/etc/cron.d/webcontrol";

# путь к папке восстановления кода - знак "/" в конце обязателен
$recovery_dir = $webcontrol_dir."recovery/"; 

# [ПЕРЕДАЧА ПОКАЗАНИЙ НА NARODMON]

# максимальное число параметров передаваемых на Narodmon
$max_narodmon_params = 8;

# максимальный размер имени (метрики) датчика в символах
$max_sensor_name_length = 16;

# максимальный размер комментария к датчику в символах
$max_sensor_comment_length = 30;

# хэш с номерами и названиями функций обработки значений (для отправки на narodmon)
# функция должна присутствовать в файле subs.cgi и называться narodmon_prc_function_НОМЕРФУНКЦИИИЗМАССИВА
$narodmon_prc_functions{1} = "округлить и вывести с десятыми";

# имя сервера
$narodmon_servername = "narodmon.ru";

# порт сервера
$narodmon_serverport = 8283;

# таймаут соединения (сек)
$narodmon_connection_timeout = 5;

# [НАСТРОЙКИ БАЗЫ Sqlite]

# путь к файлам БД 
$sql_db = $webcontrol_dir."db/webcontrol.db";
$sql_mq_db = $webcontrol_dir."db/msgqueue.db";

# путь к исходным файлам БД (сброс настроек)
$sql_db_default = $webcontrol_dir."db/webcontrol_default.db";
$sql_mq_db_default = $webcontrol_dir."db/msgqueue_default.db";

# путь к файлам содержащим sql код для создания пустых БД
$sql_code_default = $webserver_root_dir."cgi-bin/sql/webcontrol.sql";
$sql_mq_code_default = $webserver_root_dir."cgi-bin/sql/msgqueue.sql";

# путь к временному файлу для восстановления настроек
$sql_db_load = $webcontrol_dir."db/webcontrol_load.db";

# путь к резервной копии базы для сохранения настроек
$backup_db_file_path = $webcontrol_dir."db/webcontrol_backup.db";


# [ПАРАМЕТРЫ ПАРОЛЯ И ИМЕН ПОЛЬЗОВАТЕЛЕЙ]

# имя пользователя по умолчанию
$default_user="webcontrol";

# максимальное число пользователей (web-интерфейс)
$max_users = 10;

# минимальный и максимальный размер пароля (символов)
$min_pwd_length = 6;
$max_pwd_length = 20;

# минимальный и максимальный размер имени пользователя (символов)
$min_username_length = 2;
$max_username_length = 20;

# максимальная продолжительность процедуры физического восстановления пароля (минут)
$max_hw_pwd_recovery_duration_min = 3;

# массив названий уровня доступа
$access_level_name{0} = "только просмотр";
$access_level_name{1} = "обычный";
$access_level_name{2} = "специалист";


# [НАЗВАНИЯ ПУНКТОВ МЕНЮ]

$menu_name{"status"}   = "Состояние";
$menu_name{"params"}   = "Параметры";
$menu_name{"regulator"} = "Регулятор";
$menu_name{"settings"} = "Настройки";

# хэш настройки показа сообщения о загрузке страницы при нажатии на пункт меню
$show_page_loader{"status"}   = 1;
$show_page_loader{"params"}   = 1;
$show_page_loader{"regulator"} = 1;

#массив для сортировки пунктов меню
$menu_sort[0] = "status";
$menu_sort[1] = "params";
$menu_sort[2] = "regulator";
$menu_sort[3] = "settings";

# пункт меню по умолчанию (если не указан или указан неверно) 
$default_execute = "status";

# хэш признака наличия файла кода, специфичного для текущей модели регулятора
$regulator_specific_action_file_required{"status"}    = 1;
$regulator_specific_action_file_required{"params"}    = 1;
$regulator_specific_action_file_required{"regulator"} = 1;


# [НАЗВАНИЯ ДНЕЙ НЕДЕЛИ]

# хэш названий дней недели
$rusweekdays{1} = "Понедельник";
$rusweekdays{2} = "Вторник";
$rusweekdays{3} = "Среда";
$rusweekdays{4} = "Четверг";
$rusweekdays{5} = "Пятница";
$rusweekdays{6} = "Суббота";
$rusweekdays{7} = "Воскресенье";

# хэш аббревиатур дней недели
$rusweekdaysshort{1} = "Пн";
$rusweekdaysshort{2} = "Вт";
$rusweekdaysshort{3} = "Ср";
$rusweekdaysshort{4} = "Чт";
$rusweekdaysshort{5} = "Пт";
$rusweekdaysshort{6} = "Сб";
$rusweekdaysshort{7} = "Вс";


# [ПРОЧЕЕ]

# максимальное число пользовательских параметров на странице [параметры]
$max_user_params = 10;

# максимальный размер названия пользовательского параметра
$max_user_param_name_length = 70;

# максимальное время расхождения в секундах между часами регулятора и часами webcontrol после которого часы и время регулятора будут скорректированы
$max_allowed_seconds_mismatch = 10;


# [УПРАВЛЕНИЕ ЧЕРЕЗ TELEGRAM БОТА]

# хэш с шаблонами команд {название_команды}=регулятное выражение для ее поиска в тексте запроса к боту
# при подключении регулятора дополняется командами из одноименного хэша в файле XXXX_comon_subs.cgi 
$bot_commands{"status"} = qr/^статус$/;
$bot_commands{"help"} = qr/^справка$/;
$bot_commands{"address"} = qr/^адрес(|а)$/;
$bot_commands{"vpn"} = qr/^впн(| вкл)$/;

# хэши с названиями и кратким описанием команд телеграм бота (для вывода справки)
$bot_commands_help_cmdname{1} = "справка";
$bot_commands_help_cmddesc{1} = "Выводит краткую справку по доступным командам. При взаимодействии через Telegram команда доступна только тем Telegram-пользователям, которым разрешено управление системой через бота. Для NTFY доступна ВСЕМ пользователям. Может использоваться для отмены предыдущих команд, т.к. не выполняет никаких изменений.";

$bot_commands_help_cmdname{2} = "статус";
$bot_commands_help_cmddesc{2} = "Выводит текущий статус системы отопления. При взаимодействии через Telegram команда доступна для всех добавленных Telegram-пользователей, без учета доступа пользователя к управлению системой. Для NTFY доступна ВСЕМ пользователям. Может использоваться для отмены предыдущих команд, т.к. не выполняет никаких изменений.";

$bot_commands_help_cmdname{3} = "адрес\nадреса";
$bot_commands_help_cmddesc{3} = 'Выводит информацию обо всех IP-адресах, присвоенных Webcontrol.';

$bot_commands_help_cmdname{4} = "впн\nвпн вкл";
$bot_commands_help_cmddesc{4} = 'Выводит информацию о состоянии VPN-соединения устройства Webcontrol. В случае, если использована команда "впн вкл", - включает VPN.';

# максимальное количество итераций (обнаружения команд) в режиме повышенной интерактивности телеграм-бота
$number_of_cmd_iterations = 8;

# время ожидания (секунд) между итерациями в режиме повышенной интерактивности
$high_interactive_mode_iteration_delay_sec = 30; 


# [ВЗАИМОДЕЙСТВИЕ ЧЕРЕЗ ТЕЛЕГРАМ]

# максимальное количество пользователей Telegram
$max_telegram_users = 3;

# максимальное время нахождения сообщения в очереди на отправку (дней)
$max_message_queue_life_days = 5;

# таймаут операций c телеграм-ботом (сек, на сумму всех операций: поиск сервера + подкл. + получение данных)
$telegram_timeout_sec = 10;

# [ОТПРАВКА СМС]

# максимальное время нахождения SMS сообщения в очереди на отправку (дней)
$max_sms_queue_life_days = 1;


# [ВЗАИМОДЕЙСТВИЕ ЧЕРЕЗ NTFY-СЕРВЕР]

# максимальное время нахождения сообщения в очереди на отправку (дней)
$max_ntfy_queue_life_days = 3;

# таймаут операций c NTFY сервером (сек, на сумму всех операций: поиск сервера + подкл. + получение данных)
$ntfy_timeout_sec = 5;


# [НАСТРОЙКИ УВЕДОМЛЕНИЯ О ДАВЛЕНИИ ТЕПЛОНОСИТЕЛЯ В СИСТЕМЕ]

# минимальная разница (бар) между верхней и нижней границей задаваемого диапазона
$syspress_range = 0.4;


# [ЭКСПОРТ НАСТРОЕК РЕГУЛЯТОРА В TXT]

# максимальное количество файлов для экспорта настроек регулятора
$max_export_param_files = 5;

# путь к директории с файлами экспорта настроек - знак "/" в конце обязателен
$param_export_files_dir = $webserver_root_dir."webcontrol/exportparams/";

# максимальная длительность процедуры экспорта в минутах
$max_export_time_in_minutes = 30;


#[HTML ЕДИНЫЙ ДЛЯ ВСЕХ СТРАНИЦ]

# html - код в поле <head> каждой страницы (читается из файла-шаблона)
open (my $fh, '<', $page_templates_dir."head_section.html") or $html_head_section = "";
  {
	local $/;
	$html_head_section = <$fh>;
  }
close($fh);

# javascript код для скрытия заголовка меню и показа загрузчика при длительной загрузке страницы
$pageloader_js = "document.getElementById('menu-toggle').checked=false;document.getElementById('page-loader').style.display='block';document.getElementById('header-title').style.display='none'";

# реализация кода для ссылок и форм на странице
$link_pageloader_js = 'onClick="javascript:'.$pageloader_js.';"';
$form_pageloader_js = 'onSubmit="javascript:'.$pageloader_js.';"';


#[СПЕЦИФИЧНЫЕ НАСТРОЙКИ EBUSD]

# абсолютный путь к директории с конфигурационными файлами ebusd
$ebus_config_files_dir = "/etc/ebusd/config/";

# абсолютный путь к директории содержащей лог-файлы ebusd (в нашем случае совпадает с системной директорией debian для лог-файлов)
$ebusd_log_files_dir = "/var/log/";

# абсолютный путь к файлу конфигурации параметров запуска ebusd
$ebusd_start_config_file = "/etc/default/ebusd";

# путь к zip файлу, содержащему исходную базу EBUSD для конфигурации устройств 
$ebusd_config_default_file_path = $webcontrol_dir."ebusd_config/default_ebusd_config.zip";

# путь к zip временному файлу, содержащему обновления базы EBUSD для конфигурации устройств 
$ebusd_config_load_file_path = $webcontrol_dir."ebusd_config/load_ebusd_config.zip";

# хэш названий дней недели (используемых в файлах конфигурации ebusd)
$weekdays{1} = "Monday";
$weekdays{2} = "Tuesday";
$weekdays{3} = "Wednesday";
$weekdays{4} = "Thursday";
$weekdays{5} = "Friday";
$weekdays{6} = "Saturday";
$weekdays{7} = "Sunday";

# хэш типов параметров ebusd для показа единиц измерения
$param_unit{"tempv"} = "<sup>o</sup>C";
$param_unit{"pressv"} = "бар";
$param_unit{"calibrationv"} = "K";

# хэш условных адресов модулей VR32 в зависимости от их адреса по шине
$vr32_addresses{"18"} = 2;
$vr32_addresses{"38"} = 3;
$vr32_addresses{"78"} = 4;
$vr32_addresses{"f8"} = 5;
$vr32_addresses{"24"} = 6;
$vr32_addresses{"44"} = 7;
$vr32_addresses{"84"} = 8;

1;