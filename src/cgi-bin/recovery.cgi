#!/usr/bin/perl


########################################
#                                      #
#  Webcontrol code recovery script     #
#  Copyright 2023 by Stanislav Didilev #
#                                      #
########################################

# вся конфигурация в скрипте т.к. штатный файл конфигурации может быть поврежден

# абсолютный путь к корневой папке apache - знак "/" в конце обязателен
$webserver_root_dir = "/var/www/"; 

# путь к папке восстановления
$recovery_dir = $webserver_root_dir."webcontrol/recovery/";

# путь к папке для файлов gpg необходимых для проверки цифровой подписи - знак "/" в конце обязателен
$webcontrol_gpg_dir = $webserver_root_dir."webcontrol/gpg/"; 

# путь к файлам БД 
$sql_db = $webserver_root_dir."webcontrol/db/webcontrol.db";
$sql_mq_db = $webserver_root_dir."webcontrol/db/msgqueue.db";

# путь к исходным файлам БД (сброс настроек)
$sql_db_default = $webserver_root_dir."webcontrol/db/webcontrol_default.db";
$sql_mq_db_default = $webserver_root_dir."webcontrol/db/msgqueue_default.db";

# начало кода базового скрипта

# выключаем элементы управления
$controls_disable = "disabled";

# результат выполнения процедуры восстановления
$recovery_result = "";

# создаем случайное значение для правильной работы ссылок обновления (глобальная переменная)
$rnd = int(rand(999999));

# читаем код запуска восстановления
$code_recovery_key = &get_recovery_key;

# если код активации не пустой и есть образы исходного состояния кода то можно обновлять программный код (т.к. процедура аварийного восстановления заработает) + 
# если сброс дб то должны быть файлы дб по умолчанию
if ($code_recovery_key ne "" and -e $recovery_dir."cgi-bin.tar.gz" and -e $recovery_dir."cgi-bin.tar.gz.sig" and -e $recovery_dir."html.tar.gz" and -e $recovery_dir."html.tar.gz.sig")
  {
	# включаем элементы управления
	$controls_disable = "";

	# сначала читаем форму (инициализируем поля формы)
	&read_form_fields;

	# убираем случайные пробелы из ключа
	$this_recoverystartcode =~ s/ +//g;

	# сравниваем значения кода из формы и файла и если совпали - начинаем процедуру аварийного восстановления
	if ($this_recoverystartcode eq $code_recovery_key)	
	  {
		# проверяем подписи архивов аварийного восстановления
		
		# флаг ошибки
		my $signature_error = 0;
		
		# архив cgi-bin
		if (&check_signature_using_sig_file($recovery_dir."cgi-bin.tar.gz.sig") != 1)
		  {
			$signature_error = 1;
		  }
		else  # ошибок нет
		  {
			# архив html
			if (&check_signature_using_sig_file($recovery_dir."html.tar.gz.sig") != 1)
			  {
				$signature_error = 1;
			  }
		  }
		 
		# проверяем флаг
		if ($signature_error == 1)
		  {
			$recovery_result = "<p class='errtext'><strong>Ошибка</strong> проверки подписи файлов для восстановлении кода.</p>";
		  }
		else # ошибок нет - подпись верна
		  {
			# разархивируем код из резервной копии
					
			# флаг успешного разархивирования
			my $untar_success = 1;
			
			# архив cgi-bin
			
			my $tar_file_path = $recovery_dir."cgi-bin.tar.gz";
			my $destination_dir = $webserver_root_dir."cgi-bin/";

			# удаление всех файлов и директорий из директории cgi-bin кроме файла recovery.cgi 
			eval {`sudo find $destination_dir ! -name recovery.cgi ! -path $destination_dir -delete`};

			
			# разархивируем скрипты в папку cgi-bin сохраняя права на файлы. 
			# Если в архиве находится файл recovery.cgi то он пропускается (чтобы не порушить резервное восстановление)
			# корневым элементом архива должна быть папка cgi-bin (элемент пути удаляется при разархивировании)
			my $err_text = `sudo tar -xzpf $tar_file_path -C $destination_dir --exclude='recovery.cgi' --strip-components=1 2>&1`;
			
			# если ошибки
			if ($? != 0 or $err_text ne "")
			  {
				$untar_success = 0;
			  }
			else # ошибок нет - восстанавливаем второй компонент
			  {
				my $tar_file_path = $recovery_dir."html.tar.gz";
				my $destination_dir = $webserver_root_dir."html/";
				
				# разархивируем содержимое папки html сохраняя права на файлы.
				# корневым элементом архива должна быть папка html (элемент пути удаляется при разархивировании)
				my $err_text = `sudo tar -xzpf $tar_file_path -C $destination_dir --strip-components=1 2>&1`;
				
				# если ошибки
				if ($? != 0 or $err_text ne "")
				  {
					$untar_success = 0;
				  }
			  }
			
			# проверяем статус разархивирования
			if ($untar_success == 1)
			  {
				# подготавливаем сообщение об успешном восстановлении
				$recovery_result = "<p class='oktext'><strong>Восстановление кода завершено успешно</strong>.<br><a href='/'>Перейти на главную страницу</a>.</p>";

				# проверяем запрошен ли сброс настроек
				if ($this_resetsettings eq "yes")
				  {
					# есть ли файлы для сброса настроек
					if (-e $sql_db_default and -e $sql_mq_db_default)
					  {
						# производим процесс восстановления рабочей базы из файла пустой БД
						eval {`sudo sqlite3 $sql_db ".timeout 1000" ".restore $sql_db_default"`;};
						
						# производим процесс восстановления базы сообщений из файла пустой БД
						eval {`sudo sqlite3 $sql_mq_db ".timeout 1000" ".restore $sql_mq_db_default"`;};
					  }
					else
					  {
						# перезаписываем сообщение об успешнос восстановлении сообщением с ошибкой
						$recovery_result = "<p class='errtext'><strong>Ошибка:</strong> восстановление кода завершено, но при сбросе настроек программы произошла ошибка.</p>";
					  }
				  }
			  }
			else # печаль
			  {
				$recovery_result = "<p class='errtext'><strong>Ошибка</strong> при восстановлении кода из резервной копии.</p>";
			  }
		  }
	  }
  }
 else
  {
	$recovery_result = "<p class='errtext'><strong>Ошибка:</strong> аварийное восстановление невозможно т.к. отсутствуют необходимые файлы.</p>";
  }

# выводим html страницы из шаблона

my @html_template=<DATA>;

foreach $string (@html_template)
 {
	# замена в файле конструкции $переменная. на значение переменной
	$string =~ s/(\$\w+\.)/eval($name=substr($1, 1, (length($1)-2))); $$name/eeg;

	# замена в файле конструкции $переменная на значение переменной
	$string =~ s/(\$\w+)/$1/eeg;
 }

print "Content-type: text/html;charset=windows-1251"; 
print "\n\n";
print @html_template;

exit;

# ================== тут кончается сказка и начинается чистая правда (sub begin) ====================

# функция читает некоторые поля формы
sub read_form_fields{

use CGI;

$query = CGI->new;
$this_rm = $query->request_method;

if ($this_rm eq "POST")
  {
    $this_recoverystartcode = lc($query->param('recoverystartcode')); 
	$this_resetsettings = $query->param('reset_settings');
  }

return;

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

# проверяем формат ключа (латинских буквы + цифры, 32 символа)
if ($recovery_key !~/^[a-zA-Z0-9]{32}$/)
  {
	return "";	
  }

# убираем символ новой строки
chomp $recovery_key;

# возврат значения
return $recovery_key;
} 

# --------------------------------------------------------------------------------

# функция читает права на файл
# получает путь к файлу
# если файл не существует, или ошибка то возвращает пусто

sub get_filemode {
	
# чтение входных параметров
my $path_to_file = @_[0];

# проверяем контрольную сумму
if (-e $path_to_file)
  {
	# проверяем контрольную сумму
	my $filemode = `sudo stat -c %a $path_to_file 2>&1`;

	# если права получили
	if ($filemode =~ /^\d{3}$/)
	  {
		chomp $filemode;
		return $filemode;
	  }
  }
return "";
	
}

# --------------------------------------------------------------------------------

# функция проверяет подпись файла по его файлу .sig
# получает путь к файлу .sig
# возвращает 1 если подпись верна или 0 если неверна или ошибка

sub check_signature_using_sig_file {

# получаем путь к файлу .sig
my $sig_file_path = @_[0];

my $trustdb_file_path = $webcontrol_gpg_dir."trustdb.gpg"; 
my $keyring_file_path = $webcontrol_gpg_dir."pubring.kbx";

# проверяем контрольную сумму
my @signature_check = `sudo gpg --trustdb-name $trustdb_file_path --no-default-keyring --keyring $keyring_file_path --verify $sig_file_path 2>&1`;

foreach my $string (@signature_check)
   {
	# если контрольная сумма правильная
	if ($string =~ /^gpg: Good signature from/)
	  {
		return 1;
	  }
   }

return 0;

}

# --------------------------------------------------------------------------------



__DATA__

<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN" "http://www.w3.org/TR/html4/loose.dtd">
<html>

<head>
<style>

/*! normalize.css v8.0.1 | MIT License | github.com/necolas/normalize.css */

/* Document
   ========================================================================== */

/**
 * 1. Correct the line height in all browsers.
 * 2. Prevent adjustments of font size after orientation changes in iOS.
 */

html {
  line-height: 1.15; /* 1 */
  -webkit-text-size-adjust: 100%; /* 2 */
}

/* Sections
   ========================================================================== */

/**
 * Remove the margin in all browsers.
 */

body {
  margin: 0;
}

/**
 * Render the `main` element consistently in IE.
 */

main {
  display: block;
}

/**
 * Correct the font size and margin on `h1` elements within `section` and
 * `article` contexts in Chrome, Firefox, and Safari.
 */

h1 {
  font-size: 2em;
  margin: 0.67em 0;
}

/* Grouping content
   ========================================================================== */

/**
 * 1. Add the correct box sizing in Firefox.
 * 2. Show the overflow in Edge and IE.
 */

hr {
  box-sizing: content-box; /* 1 */
  height: 0; /* 1 */
  overflow: visible; /* 2 */
}

/**
 * 1. Correct the inheritance and scaling of font size in all browsers.
 * 2. Correct the odd `em` font sizing in all browsers.
 */

pre {
  font-family: monospace, monospace; /* 1 */
  font-size: 1em; /* 2 */
}

/* Text-level semantics
   ========================================================================== */

/**
 * Remove the gray background on active links in IE 10.
 */

a {
  background-color: transparent;
}

/**
 * 1. Remove the bottom border in Chrome 57-
 * 2. Add the correct text decoration in Chrome, Edge, IE, Opera, and Safari.
 */

abbr[title] {
  border-bottom: none; /* 1 */
  text-decoration: underline; /* 2 */
  text-decoration: underline dotted; /* 2 */
}

/**
 * Add the correct font weight in Chrome, Edge, and Safari.
 */

b,
strong {
  font-weight: bolder;
}

/**
 * 1. Correct the inheritance and scaling of font size in all browsers.
 * 2. Correct the odd `em` font sizing in all browsers.
 */

code,
kbd,
samp {
  font-family: monospace, monospace; /* 1 */
  font-size: 1em; /* 2 */
}

/**
 * Add the correct font size in all browsers.
 */

small {
  font-size: 80%;
}

/**
 * Prevent `sub` and `sup` elements from affecting the line height in
 * all browsers.
 */

sub,
sup {
  font-size: 75%;
  line-height: 0;
  position: relative;
  vertical-align: baseline;
}

sub {
  bottom: -0.25em;
}

sup {
  top: -0.5em;
}

/* Embedded content
   ========================================================================== */

/**
 * Remove the border on images inside links in IE 10.
 */

img {
  border-style: none;
}

/* Forms
   ========================================================================== */

/**
 * 1. Change the font styles in all browsers.
 * 2. Remove the margin in Firefox and Safari.
 */

button,
input,
optgroup,
select,
textarea {
  font-family: inherit; /* 1 */
  font-size: 100%; /* 1 */
  line-height: 1.15; /* 1 */
  margin: 0; /* 2 */
}

/**
 * Show the overflow in IE.
 * 1. Show the overflow in Edge.
 */

button,
input { /* 1 */
  overflow: visible;
}

/**
 * Remove the inheritance of text transform in Edge, Firefox, and IE.
 * 1. Remove the inheritance of text transform in Firefox.
 */

button,
select { /* 1 */
  text-transform: none;
}

/**
 * Correct the inability to style clickable types in iOS and Safari.
 */

button,
[type="button"],
[type="reset"],
[type="submit"] {
  -webkit-appearance: button;
}

/**
 * Remove the inner border and padding in Firefox.
 */

button::-moz-focus-inner,
[type="button"]::-moz-focus-inner,
[type="reset"]::-moz-focus-inner,
[type="submit"]::-moz-focus-inner {
  border-style: none;
  padding: 0;
}

/**
 * Restore the focus styles unset by the previous rule.
 */

button:-moz-focusring,
[type="button"]:-moz-focusring,
[type="reset"]:-moz-focusring,
[type="submit"]:-moz-focusring {
  outline: 1px dotted ButtonText;
}

/**
 * Correct the padding in Firefox.
 */

fieldset {
  padding: 0.35em 0.75em 0.625em;
}

/**
 * 1. Correct the text wrapping in Edge and IE.
 * 2. Correct the color inheritance from `fieldset` elements in IE.
 * 3. Remove the padding so developers are not caught out when they zero out
 *    `fieldset` elements in all browsers.
 */

legend {
  box-sizing: border-box; /* 1 */
  color: inherit; /* 2 */
  display: table; /* 1 */
  max-width: 100%; /* 1 */
  padding: 0; /* 3 */
  white-space: normal; /* 1 */
}

/**
 * Add the correct vertical alignment in Chrome, Firefox, and Opera.
 */

progress {
  vertical-align: baseline;
}

/**
 * Remove the default vertical scrollbar in IE 10+.
 */

textarea {
  overflow: auto;
}

/**
 * 1. Add the correct box sizing in IE 10.
 * 2. Remove the padding in IE 10.
 */

[type="checkbox"],
[type="radio"] {
  box-sizing: border-box; /* 1 */
  padding: 0; /* 2 */
}

/**
 * Correct the cursor style of increment and decrement buttons in Chrome.
 */

[type="number"]::-webkit-inner-spin-button,
[type="number"]::-webkit-outer-spin-button {
  height: auto;
}

/**
 * 1. Correct the odd appearance in Chrome and Safari.
 * 2. Correct the outline style in Safari.
 */

[type="search"] {
  -webkit-appearance: textfield; /* 1 */
  outline-offset: -2px; /* 2 */
}

/**
 * Remove the inner padding in Chrome and Safari on macOS.
 */

[type="search"]::-webkit-search-decoration {
  -webkit-appearance: none;
}

/**
 * 1. Correct the inability to style clickable types in iOS and Safari.
 * 2. Change font properties to `inherit` in Safari.
 */

::-webkit-file-upload-button {
  -webkit-appearance: button; /* 1 */
  font: inherit; /* 2 */
}

/* Interactive
   ========================================================================== */

/*
 * Add the correct display in Edge, IE 10+, and Firefox.
 */

details {
  display: block;
}

/*
 * Add the correct display in all browsers.
 */

summary {
  display: list-item;
}

/* Misc
   ========================================================================== */

/**
 * Add the correct display in IE 10+.
 */

template {
  display: none;
}

/**
 * Add the correct display in IE 10.
 */

[hidden] {
  display: none;
}



*,
*:after,
*:before {
  box-sizing: inherit;
}

html {
  box-sizing: border-box;
  font-size: 62.5%;
}

body {
  color: #606c76;
  font-family: 'Roboto', 'Helvetica Neue', 'Helvetica', 'Arial', sans-serif;
  font-size: 1.6em;
  font-weight: 300;
  letter-spacing: .01em;
  line-height: 1.6;
}

blockquote {
  border-left: 0.3rem solid #d1d1d1;
  margin-left: 0;
  margin-right: 0;
  padding: 1rem 1.5rem;
}

blockquote *:last-child {
  margin-bottom: 0;
}

.button,
button,
input[type='button'],
input[type='reset'],
input[type='submit'] {
  background-color: #398579;
  border: 0.1rem solid #398579;
  border-radius: .4rem;
  color: #fff;
  cursor: pointer;
  display: inline-block;
  font-size: 1.1rem;
  font-weight: 700;
  height: 3.8rem;
  letter-spacing: .1rem;
  line-height: 3.8rem;
  padding: 0 3.0rem;
  text-align: center;
  text-decoration: none;
  text-transform: uppercase;
  white-space: nowrap;
}

.button:focus, .button:hover,
button:focus,
button:hover,
input[type='button']:focus,
input[type='button']:hover,
input[type='reset']:focus,
input[type='reset']:hover,
input[type='submit']:focus,
input[type='submit']:hover {
  background-color: #606c76;
  border-color: #606c76;
  color: #fff;
  outline: 0;
}

.button[disabled],
button[disabled],
input[type='button'][disabled],
input[type='reset'][disabled],
input[type='submit'][disabled] {
  cursor: default;
  opacity: .5;
}

.button[disabled]:focus, .button[disabled]:hover,
button[disabled]:focus,
button[disabled]:hover,
input[type='button'][disabled]:focus,
input[type='button'][disabled]:hover,
input[type='reset'][disabled]:focus,
input[type='reset'][disabled]:hover,
input[type='submit'][disabled]:focus,
input[type='submit'][disabled]:hover {
  background-color: #398579;
  border-color: #398579;
}

.button.button-outline,
button.button-outline,
input[type='button'].button-outline,
input[type='reset'].button-outline,
input[type='submit'].button-outline {
  background-color: transparent;
  color: #398579;
}

.button.button-outline:focus, .button.button-outline:hover,
button.button-outline:focus,
button.button-outline:hover,
input[type='button'].button-outline:focus,
input[type='button'].button-outline:hover,
input[type='reset'].button-outline:focus,
input[type='reset'].button-outline:hover,
input[type='submit'].button-outline:focus,
input[type='submit'].button-outline:hover {
  background-color: transparent;
  border-color: #606c76;
  color: #606c76;
}

.button.button-outline[disabled]:focus, .button.button-outline[disabled]:hover,
button.button-outline[disabled]:focus,
button.button-outline[disabled]:hover,
input[type='button'].button-outline[disabled]:focus,
input[type='button'].button-outline[disabled]:hover,
input[type='reset'].button-outline[disabled]:focus,
input[type='reset'].button-outline[disabled]:hover,
input[type='submit'].button-outline[disabled]:focus,
input[type='submit'].button-outline[disabled]:hover {
  border-color: inherit;
  color: #398579;
}

.button.button-clear,
button.button-clear,
input[type='button'].button-clear,
input[type='reset'].button-clear,
input[type='submit'].button-clear {
  background-color: transparent;
  border-color: transparent;
  color: #398579;
}

.button.button-clear:focus, .button.button-clear:hover,
button.button-clear:focus,
button.button-clear:hover,
input[type='button'].button-clear:focus,
input[type='button'].button-clear:hover,
input[type='reset'].button-clear:focus,
input[type='reset'].button-clear:hover,
input[type='submit'].button-clear:focus,
input[type='submit'].button-clear:hover {
  background-color: transparent;
  border-color: transparent;
  color: #606c76;
}

.button.button-clear[disabled]:focus, .button.button-clear[disabled]:hover,
button.button-clear[disabled]:focus,
button.button-clear[disabled]:hover,
input[type='button'].button-clear[disabled]:focus,
input[type='button'].button-clear[disabled]:hover,
input[type='reset'].button-clear[disabled]:focus,
input[type='reset'].button-clear[disabled]:hover,
input[type='submit'].button-clear[disabled]:focus,
input[type='submit'].button-clear[disabled]:hover {
  color: #398579;
}

code {
  background: #f4f5f6;
  border-radius: .4rem;
  font-size: 86%;
  margin: 0 .2rem;
  padding: .2rem .5rem;
  white-space: nowrap;
}

pre {
  background: #f4f5f6;
  border-left: 0.3rem solid #398579;
  overflow-y: hidden;
}

pre > code {
  border-radius: 0;
  display: block;
  padding: 1rem 1.5rem;
  white-space: pre;
}

hr {
  border: 0;
  border-top: 0.1rem solid #cccccc;
  margin: 3.0rem 0;
}

input[type='color'],
input[type='date'],
input[type='datetime'],
input[type='datetime-local'],
input[type='email'],
input[type='month'],
input[type='number'],
input[type='password'],
input[type='search'],
input[type='tel'],
input[type='text'],
input[type='url'],
input[type='week'],
input:not([type]),
textarea,
select {
  -webkit-appearance: none;
  background-color: transparent;
  border: 0.1rem solid #d1d1d1;
  border-radius: .4rem;
  box-shadow: none;
  box-sizing: inherit;
  height: 3.8rem;
  padding: .6rem 1.0rem .7rem;
  width: 100%;
  color: #000000;
}

input[type='color']:focus,
input[type='date']:focus,
input[type='datetime']:focus,
input[type='datetime-local']:focus,
input[type='email']:focus,
input[type='month']:focus,
input[type='number']:focus,
input[type='password']:focus,
input[type='search']:focus,
input[type='tel']:focus,
input[type='text']:focus,
input[type='url']:focus,
input[type='week']:focus,
input:not([type]):focus,
textarea:focus,
select:focus {
  border-color: #398579;
  outline: 0;
}

select {
  background: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 8" width="30"><path fill="%23d1d1d1" d="M0,0l6,8l6-8"/></svg>') center right no-repeat;
  padding-right: 3.0rem;
}

select:focus {
  background-image: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 8" width="30"><path fill="%23398579" d="M0,0l6,8l6-8"/></svg>');
}

select[multiple] {
  background: none;
  height: auto;
}

textarea {
  min-height: 6.5rem;
}

label,
legend {
  display: block;
  font-size: 1.6rem;
  font-weight: 700;
  margin-bottom: .5rem;
}

fieldset {
  border-width: 0;
  padding: 0;
}

input[type='checkbox'],
input[type='radio'] {
  display: inline;
}

.label-inline {
  display: inline-block;
  font-weight: normal;
  margin-left: .5rem;
}

.container {
  margin: 0 auto;
  max-width: 40.0rem;
  padding: 0 2.0rem;
  position: relative;
  width: 100%;
}

.row {
  display: flex;
  flex-direction: column;
  padding: 0;
  width: 100%;
}

.row.row-no-padding {
  padding: 0;
}

.row.row-no-padding > .column {
  padding: 0;
}

.row.row-wrap {
  flex-wrap: wrap;
}

.row.row-top {
  align-items: flex-start;
}

.row.row-bottom {
  align-items: flex-end;
}

.row.row-center {
  align-items: center;
}

.row.row-stretch {
  align-items: stretch;
}

.row.row-baseline {
  align-items: baseline;
}

.row .column {
  display: block;
  flex: 1 1 auto;
  margin-left: 0;
  max-width: 100%;
  width: 100%;
}

.row .column.column-offset-10 {
  margin-left: 10%;
}

.row .column.column-offset-20 {
  margin-left: 20%;
}

.row .column.column-offset-25 {
  margin-left: 25%;
}

.row .column.column-offset-33, .row .column.column-offset-34 {
  margin-left: 33.3333%;
}

.row .column.column-offset-40 {
  margin-left: 40%;
}

.row .column.column-offset-50 {
  margin-left: 50%;
}

.row .column.column-offset-60 {
  margin-left: 60%;
}

.row .column.column-offset-66, .row .column.column-offset-67 {
  margin-left: 66.6666%;
}

.row .column.column-offset-75 {
  margin-left: 75%;
}

.row .column.column-offset-80 {
  margin-left: 80%;
}

.row .column.column-offset-90 {
  margin-left: 90%;
}

.row .column.column-10 {
  flex: 0 0 10%;
  max-width: 10%;
}

.row .column.column-20 {
  flex: 0 0 20%;
  max-width: 20%;
}

.row .column.column-25 {
  flex: 0 0 25%;
  max-width: 25%;
}

.row .column.column-33, .row .column.column-34 {
  flex: 0 0 33.3333%;
  max-width: 33.3333%;
}

.row .column.column-40 {
  flex: 0 0 40%;
  max-width: 40%;
}

.row .column.column-50 {
  flex: 0 0 50%;
  max-width: 50%;
}

.row .column.column-60 {
  flex: 0 0 60%;
  max-width: 60%;
}

.row .column.column-66, .row .column.column-67 {
  flex: 0 0 66.6666%;
  max-width: 66.6666%;
}

.row .column.column-75 {
  flex: 0 0 75%;
  max-width: 75%;
}

.row .column.column-80 {
  flex: 0 0 80%;
  max-width: 80%;
}

.row .column.column-90 {
  flex: 0 0 90%;
  max-width: 90%;
}

.row .column .column-top {
  align-self: flex-start;
}

.row .column .column-bottom {
  align-self: flex-end;
}

.row .column .column-center {
  align-self: center;
}

@media (min-width: 40rem) {
  .row {
    flex-direction: row;
    margin-left: -1.0rem;
    width: calc(100% + 0.0rem);
  }
  .row .column {
    margin-bottom: inherit;
    padding: 0 1.0rem;
  }
}

a {
  color: #398579;
  text-decoration: underline;
}

a:focus, a:hover {
  color: #606c76;
}

dl,
ol,
ul {
  list-style: none;
  margin-top: 0;
  padding-left: 0;
}

dl dl,
dl ol,
dl ul,
ol dl,
ol ol,
ol ul,
ul dl,
ul ol,
ul ul {
  font-size: 90%;
  margin: 1.5rem 0 1.5rem 3.0rem;
}

ol {
  list-style: decimal inside;
}

ul {
  list-style: circle inside;
}

.button,
button,
dd,
dt,
li {
  margin-bottom: 1.0rem;
}

fieldset,
input,
select,
textarea {
  margin-bottom: 1.5rem;
}

blockquote,
dl,
figure,
form,
ol,
p,
pre,
table,
ul {
  margin-bottom: 2.5rem;
}

table {
  border-spacing: 0;
  display: block;
  overflow-x: auto;
  text-align: left;
  width: 100%;
}

td,
th {
  border-bottom: 0.1rem solid #e1e1e1;
  padding: 1.2rem 1.5rem;
}

td:first-child,
th:first-child {
  padding-left: 0;
}

td:last-child,
th:last-child {
  padding-right: 0;
}

@media (min-width: 20rem) {
  table {
    display: table;
    overflow-x: initial;
  }
}

b,
strong {
  font-weight: bold;
}

p {
  margin-top: 0;
}

h1,
h2,
h3,
h4,
h5,
h6 {
  font-weight: 300;
  letter-spacing: -.1rem;
  margin-bottom: 2.0rem;
  margin-top: 0;
}

h1 {
  font-size: 4.6rem;
  line-height: 1.2;
}

h2 {
  font-size: 3.6rem;
  line-height: 1.25;
}

h3 {
  font-size: 2.8rem;
  line-height: 1.3;
}

h4 {
  font-size: 2.2rem;
  letter-spacing: -.08rem;
  line-height: 1.35;
}

h5 {
  font-size: 1.8rem;
  letter-spacing: -.05rem;
  line-height: 1.5;
}

h6 {
  font-size: 1.6rem;
  letter-spacing: 0;
  line-height: 1.4;
}

img {
  max-width: 100%;
}

.clearfix:after {
  clear: both;
  content: ' ';
  display: table;
}

.float-left {
  float: left;
}

.float-right {
  float: right;
}

html,body {
  margin: 0;

width: 100%;
  height: 100%;

}


* {
  box-sizing: border-box;
}

.top-nav {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  background-color: #398579;
  color: #FFF;
  height: 50px;
  padding: 1em;
  position: fixed;
  width: 100%;
  z-index:999;
}


.menu > li {
  margin: 0 1rem;
  overflow: hidden;
}


.menu-button-container {
  display: flex;
  height: 100%;
  width: 30px;
  cursor: pointer;
  flex-direction: column;
  justify-content: center;
  align-items: center;
}


 #menu-toggle {
  display: none;
}

.menu-button,
.menu-button::before,
.menu-button::after {
  display: block;
  background-color: #fff;
  position: absolute;
  height: 4px;
  width: 30px;
  border-radius: 2px;
}

.menu-button::before {
  content: '';
  margin-top: -8px;
}

.menu-button::after {
  content: '';
  margin-top: 8px;
}

 #menu-toggle:checked + .menu-button-container .menu-button::before {
  margin-top: 0px;
  transform: rotate(405deg);
}

 #menu-toggle:checked + .menu-button-container .menu-button {
  background: rgba(255, 255, 255, 0);
}

 #menu-toggle:checked + .menu-button-container .menu-button::after {
  margin-top: 0px;
  transform: rotate(-405deg);
}

.menu {
    position: absolute;
    top: 0;
    margin-top: 50px;
    left: 0;
    flex-direction: column;
    width: 100%;
    justify-content: center;
    align-items: center;
}

#menu-toggle ~ .menu li {
    height: 0;
    margin: 0;
    padding: 0;
    border: 0;
 /*   transition: height 400ms cubic-bezier(0.23, 1, 0.32, 1); */
}

#menu-toggle:checked ~ .menu li {
    border: 1px solid #333;
    height: 3em;
    padding: 0.5em;
 /*   transition: height 400ms cubic-bezier(0.23, 1, 0.32, 1); */
}

.menu > li {
    display: flex;
    justify-content: center;
    margin: 0;
    padding: 0.5em 0;
    width: 100%;
    color: white;
    background-color: #222;
}
  
.menu > li:not(:last-child) {
    border-bottom: 1px solid #444;
}


/* Roboto light */

@font-face {
    font-family: "Roboto";
    src: url("/fonts/Roboto-Light.eot");
    src: url("/fonts/Roboto-Light.eot?#iefix") format('embedded-opentype'),
         url("/fonts/Roboto-Light.woff2") format('woff2'),
         url("/fonts/Roboto-Light.woff") format('woff'),
         url("/fonts/Roboto-Light.ttf") format('truetype');
    font-weight: 300;
    font-style: normal;
}


/* Roboto regular */

@font-face {
    font-family: "Roboto";
    src: url("/fonts/Roboto-Regular.eot");
    src: url("/fonts/Roboto-Regular.eot?#iefix") format('embedded-opentype'),
         url("/fonts/Roboto-Regular.woff2") format('woff2'),
         url("/fonts/Roboto-Regular.woff") format('woff'),
         url("/fonts/Roboto-Regular.ttf") format('truetype');
    font-weight: 400;
    font-style: normal;
}


/* Roboto italic */

@font-face {
    font-family: "Roboto";
    src: url('/fonts/Roboto-Italic.eot');
    src: url('/fonts/Roboto-Italic.eot?#iefix') format('embedded-opentype'),
         url('/fonts/Roboto-Italic.woff2') format('woff2'),
         url('/fonts/Roboto-Italic.woff') format('woff'),
         url('/fonts/Roboto-Italic.ttf') format('truetype');
    font-weight: 400;
    font-style: italic;
}


/* Roboto bold #f2dfc7;  */

@font-face {
    font-family: "Roboto";
    src: url('/fonts/Roboto-Bold.eot');
    src: url('/fonts/Roboto-Bold.eot?#iefix') format('embedded-opentype'),
         url('/fonts/Roboto-Bold.woff2') format('woff2'),
         url('/fonts/Roboto-Bold.woff') format('woff'),
         url('/fonts/Roboto-Bold.ttf') format('truetype');
    font-weight: 700;
    font-style: normal;
}



.errtext {
    color: #be5e00;
}


.oktext {
    color: #398579;
}


.menulink {
    color: #ffffff;
    text-decoration: none;
}


.headerlink {
    color: #ffffff;
    text-decoration: none;
	font-weight: bold;
}

.headerlink:hover {
  color: #e0e0e0;
}

.headerlink:focus {
  color: #e0e0e0;
}

	
.hcdatatable {
	border-bottom: none; 
	padding-bottom:0.2rem; 
	padding-top:0.2rem;
}




#page-loader {
  position:fixed;
  top: 0;
  bottom:0;
  left:0;
  right:0;
  z-index:998;
  display:none;
  text-align:center;
  background-color: rgba(255, 255, 255, 1.0);
}

</style>

<meta http-equiv="Content-Type" content="text/html; charset=windows-1251">
<meta name="viewport" content="width=device-width, initial-scale=1.0, minimal-ui">
<meta name="msapplication-TileColor" content="#489268">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="#cecfd0">
<meta name="apple-mobile-web-app-title" content="Webcontrol">
<meta name="application-name" content="EBUSD webcontrol">
<meta name="format-detection" content="telephone=no">
<meta name="theme-color" content="#cecfd0">
<title>Аварийное восстановление Webcontrol</title>
</head>

<body>
<div class="container">
  <div class="row">
    <div class="column-center">
	<center><br><br>
	<h2>Webcontrol<br></h2>
	</center>
	<center><h4><br>Аварийное восстановление<br>программного кода</h4>
	<p>Введите <strong>код запуска процедуры аварийного восстановления</strong>, приведенный на странице обновления программного кода. После этого нажмите кнопку "начать аварийное восстановление".</p>
	<form method="post" action="/cgi-bin/recovery.cgi?rnd=$rnd" $form_pageloader_js>
	<p><input type="text" name="recoverystartcode" value="" $controls_disable></p>
	<p><input type="checkbox" name="reset_settings" value="yes" $controls_disable>&nbsp;&nbsp;<strong>сбросить настройки программы</strong><br>
	<small>Если галочка установлена, то в процессе восстановления настройки программы будут сброшены на значения по умолчанию. Рекомендуется производить сброс настроек если после восстановления Вы предполагаете что конфигурация программы повреждена.</small>
	</p>
	
	$recovery_result
    <p><small>Во время аварийного восстановления программный код приводится к состоянию на момент создания образа ПО. Все обновления кода (если устанавливались) будут утрачены.</small></p>
	<input class="button" type="submit" value="начать аварийное восстановление" $controls_disable>
	</center>	
    </div>
  </div>
</div>
</boby>
</html>
