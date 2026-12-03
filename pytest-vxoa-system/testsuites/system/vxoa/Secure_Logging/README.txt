
[root@dhcpfailover-tga etc]# cat rsyslog.conf
# rsyslog configuration file

# For more information see /usr/share/doc/rsyslog-*/rsyslog_conf.html
# or latest version online at http://www.rsyslog.com/doc/rsyslog_conf.html
# If you experience problems, see http://www.rsyslog.com/doc/troubleshoot.html

#### GLOBAL DIRECTIVES ####

# Where to place auxiliary files
global(workDirectory="/var/lib/rsyslog")

global(
DefaultNetstreamDriver="ossl"
DefaultNetstreamDriverCAFile="/root/New_certs/ca.crt"
DefaultNetstreamDriverCertFile="/root/New_certs/server.crt"
DefaultNetstreamDriverKeyFile="/root/New_certs/server.key"
#DefaultNetstreamDriverCAFile="/root/New_certs/ca.crt"
#DefaultNetstreamDriverCertFile="/root/New_certs/server.crt"
#DefaultNetstreamDriverKeyFile="/root/New_certs/server.key"
)
# Use default timestamp format
module(load="builtin:omfile" Template="RSYSLOG_TraditionalFileFormat")

# Include all config files in /etc/rsyslog.d/
include(file="/etc/rsyslog.d/*.conf" mode="optional")

#### MODULES ####

module(load="imuxsock"    # provides support for local system logging (e.g. via logger command)
       SysSock.Use="off") # Turn off message reception via local log socket;
                          # local messages are retrieved through imjournal now.
module(load="imjournal"             # provides access to the systemd journal
       StateFile="imjournal.state") # File to store the position in the journal
#module(load="imklog") # reads kernel messages (the same are read from journald)
#module(load="immark") # provides --MARK-- message capability

# Provides TCP syslog reception
# for parameters see http://www.rsyslog.com/doc/imtcp.html
 # needs to be done just once

#### RULES ####

# Log all kernel messages to the console.
# Logging much else clutters up the screen.
#kern.*                                                 /dev/console

# Log anything (except mail) of level info or higher.
# Don't log private authentication messages!
*.info;mail.none;authpriv.none;cron.none                /var/log/messages

# The authpriv file has restricted access.
authpriv.*                                              /var/log/secure

# Log all the mail messages in one place.
mail.*                                                  -/var/log/maillog


# Log cron stuff
cron.*                                                  /var/log/cron

# Everybody gets emergency messages
*.emerg                                                 :omusrmsg:*

# Save news errors of level crit and higher in a special file.
uucp,news.crit                                          /var/log/spooler

# Save boot messages also to boot.log
local7.*                                                /var/log/boot.log

# Provides UDP syslog reception
# for parameters see http://www.rsyslog.com/doc/imudp.html
module(load="imudp") # needs to be done just once
input(type="imudp" port="514")


module(load="imtcp")
input(type="imtcp" port="514")

$template RemoteLogs,"/var/log/%HOSTNAME%.log"
*.* ?RemoteLogs
&stop
[root@dhcpfailover-tga etc]#

+++++++++++++++=================================================================================+++++++++++++++++++

[root@dhcpfailover-tga etc]# cat rsyslog.conf.tcpssl
# rsyslog configuration file

# For more information see /usr/share/doc/rsyslog-*/rsyslog_conf.html
# or latest version online at http://www.rsyslog.com/doc/rsyslog_conf.html
# If you experience problems, see http://www.rsyslog.com/doc/troubleshoot.html

#### GLOBAL DIRECTIVES ####

# Where to place auxiliary files
global(workDirectory="/var/lib/rsyslog")

global(
DefaultNetstreamDriver="ossl"
DefaultNetstreamDriverCAFile="/root/New_certs/ca.crt"
DefaultNetstreamDriverCertFile="/root/New_certs/server.crt"
DefaultNetstreamDriverKeyFile="/root/New_certs/server.key"
#DefaultNetstreamDriverCAFile="/root/New_certs/ca.crt"
#DefaultNetstreamDriverCertFile="/root/New_certs/server.crt"
#DefaultNetstreamDriverKeyFile="/root/New_certs/server.key"
)
# Use default timestamp format
module(load="builtin:omfile" Template="RSYSLOG_TraditionalFileFormat")

# Include all config files in /etc/rsyslog.d/
include(file="/etc/rsyslog.d/*.conf" mode="optional")

#### MODULES ####

module(load="imuxsock"    # provides support for local system logging (e.g. via logger command)
       SysSock.Use="off") # Turn off message reception via local log socket;
                          # local messages are retrieved through imjournal now.
module(load="imjournal"             # provides access to the systemd journal
       StateFile="imjournal.state") # File to store the position in the journal
#module(load="imklog") # reads kernel messages (the same are read from journald)
#module(load="immark") # provides --MARK-- message capability

# Provides TCP syslog reception
# for parameters see http://www.rsyslog.com/doc/imtcp.html
 # needs to be done just once
#input(type="imtcp" port="333")

#### RULES ####

# Log all kernel messages to the console.
# Logging much else clutters up the screen.
#kern.*                                                 /dev/console

# Log anything (except mail) of level info or higher.
# Don't log private authentication messages!
*.info;mail.none;authpriv.none;cron.none                /var/log/messages

# The authpriv file has restricted access.
authpriv.*                                              /var/log/secure

# Log all the mail messages in one place.
mail.*                                                  -/var/log/maillog


# Log cron stuff
cron.*                                                  /var/log/cron

# Everybody gets emergency messages
*.emerg                                                 :omusrmsg:*

# Save news errors of level crit and higher in a special file.
uucp,news.crit                                          /var/log/spooler

# Save boot messages also to boot.log
local7.*                                                /var/log/boot.log

# Provides UDP syslog reception
# for parameters see http://www.rsyslog.com/doc/imudp.html
module(load="imudp") # needs to be done just once
input(type="imudp" port="222")


module(load="imtcp"
      StreamDriver.Name="ossl"
      StreamDriver.Mode="1"
      StreamDriver.Authmode="anon" # needs to be done just once
      )
input(type="imtcp" port="333")

$template RemoteLogs,"/var/log/%HOSTNAME%.log"
*.* ?RemoteLogs
&stop
[root@dhcpfailover-tga etc]#

+++++++++++++++=================================================================================+++++++++++++++++++
[root@dhcpfailover-tga etc]# cat rsyslog.conf.tcpudp
# rsyslog configuration file

# For more information see /usr/share/doc/rsyslog-*/rsyslog_conf.html
# or latest version online at http://www.rsyslog.com/doc/rsyslog_conf.html
# If you experience problems, see http://www.rsyslog.com/doc/troubleshoot.html

#### GLOBAL DIRECTIVES ####

# Where to place auxiliary files
global(workDirectory="/var/lib/rsyslog")

global(
DefaultNetstreamDriver="ossl"
DefaultNetstreamDriverCAFile="/root/New_certs/ca.crt"
DefaultNetstreamDriverCertFile="/root/New_certs/server.crt"
DefaultNetstreamDriverKeyFile="/root/New_certs/server.key"
#DefaultNetstreamDriverCAFile="/root/New_certs/ca.crt"
#DefaultNetstreamDriverCertFile="/root/New_certs/server.crt"
#DefaultNetstreamDriverKeyFile="/root/New_certs/server.key"
)
# Use default timestamp format
module(load="builtin:omfile" Template="RSYSLOG_TraditionalFileFormat")

# Include all config files in /etc/rsyslog.d/
include(file="/etc/rsyslog.d/*.conf" mode="optional")

#### MODULES ####

module(load="imuxsock"    # provides support for local system logging (e.g. via logger command)
       SysSock.Use="off") # Turn off message reception via local log socket;
                          # local messages are retrieved through imjournal now.
module(load="imjournal"             # provides access to the systemd journal
       StateFile="imjournal.state") # File to store the position in the journal
#module(load="imklog") # reads kernel messages (the same are read from journald)
#module(load="immark") # provides --MARK-- message capability

# Provides TCP syslog reception
# for parameters see http://www.rsyslog.com/doc/imtcp.html
 # needs to be done just once

#### RULES ####

# Log all kernel messages to the console.
# Logging much else clutters up the screen.
#kern.*                                                 /dev/console

# Log anything (except mail) of level info or higher.
# Don't log private authentication messages!
*.info;mail.none;authpriv.none;cron.none                /var/log/messages

# The authpriv file has restricted access.
authpriv.*                                              /var/log/secure

# Log all the mail messages in one place.
mail.*                                                  -/var/log/maillog


# Log cron stuff
cron.*                                                  /var/log/cron

# Everybody gets emergency messages
*.emerg                                                 :omusrmsg:*

# Save news errors of level crit and higher in a special file.
uucp,news.crit                                          /var/log/spooler

# Save boot messages also to boot.log
local7.*                                                /var/log/boot.log

# Provides UDP syslog reception
# for parameters see http://www.rsyslog.com/doc/imudp.html
module(load="imudp") # needs to be done just once
input(type="imudp" port="514")


module(load="imtcp")
input(type="imtcp" port="514")

$template RemoteLogs,"/var/log/%HOSTNAME%.log"
*.* ?RemoteLogs
&stop
[root@dhcpfailover-tga etc]#

