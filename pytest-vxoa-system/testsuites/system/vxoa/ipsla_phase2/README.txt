THESE ARE THE STEPS TO BE PERFORMED ON AUTOFEAT3-WANEM
========================================================

Step #1: add a Dns entry for autofeat3-tge ip on the wanem :

			[root@autofeat3-wanem ~]# cat /etc/hosts
			<redacted-ip>   localhost localhost.localdomain localhost4 localhost4.localdomain4
			<redacted-ip>         localhost localhost.localdomain localhost6 localhost6.localdomain6
			<redacted-ip> autofeat3-tge.com <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< check this
			[root@autofeat3-wanem ~]#

Step #2: Restart DNS service to reflect the changes:

			[root@autofeat3-wanem ~]# systemctl restart dnsmasq.service
			[root@autofeat3-wanem ~]#




THESE ARE THE STEPS TO BE PERFORMED ON AUTOFEAT3-TGE
========================================================
Step #1 : Create a file index.html as below

			[root@autofeat3-tge ~]# cd /var/www/html/

			[root@autofeat3-tge html]# ls -lrt
			total 4
			-rw-r--r-- 1 root root 30 Aug  1 00:27 index.html

			[root@autofeat3-tge html]# cat index.html
			<html>
			<h1>Hello</h1>
			</html>
			[root@autofeat3-tge html]#

Step #2 : If not installed , please install mod_ssl . command = yum install mod_ssl

			[root@autofeat3-tge ssl]# yum install mod_ssl
			Last metadata expiration check: 0:07:26 ago on Tue 01 Aug 2023 12:23:52 AM PDT.
			Dependencies resolved.
			=============================================================================================
			 Package            Architecture      Version                       Repository          Size
			=============================================================================================
			Installing:
			 mod_ssl            x86_64            1:2.4.46-1.fc32               updates            116 k
			Installing dependencies:
			 sscg               x86_64            2.6.2-1.fc32                  updates             46 k

			Transaction Summary
			=============================================================================================
			Install  2 Packages

			Total download size: 162 k
			Installed size: 374 k
			Is this ok [y/N]: y
			Downloading Packages:
			(1/2): sscg-2.6.2-1.fc32.x86_64.rpm                          123 kB/s |  46 kB     00:00
			(2/2): mod_ssl-2.4.46-1.fc32.x86_64.rpm                      247 kB/s | 116 kB     00:00
			---------------------------------------------------------------------------------------------
			Total                                                         19 kB/s | 162 kB     00:08
			Running transaction check
			Transaction check succeeded.
			Running transaction test
			Transaction test succeeded.
			Running transaction
			  Preparing        :                                                                     1/1
			  Installing       : sscg-2.6.2-1.fc32.x86_64                                            1/2
			  Installing       : mod_ssl-1:2.4.46-1.fc32.x86_64                                      2/2
			  Running scriptlet: mod_ssl-1:2.4.46-1.fc32.x86_64                                      2/2
			  Verifying        : mod_ssl-1:2.4.46-1.fc32.x86_64                                      1/2
			  Verifying        : sscg-2.6.2-1.fc32.x86_64                                            2/2

			Installed:
			  mod_ssl-1:2.4.46-1.fc32.x86_64                   sscg-2.6.2-1.fc32.x86_64

			Complete!
			[root@autofeat3-tge ssl]#
			[root@autofeat3-tge ssl]#


Step #3 : Create ssl Certifcates as below:

			[root@autofeat3-tge ssl]# openssl   req -newkey rsa:4096 -x509 -sha512 -days 365 -nodes -out autofeat3-tge.com.crt -keyout autofeat3-tge.com.key
			Generating a RSA private key
			.......................................................................................................++++
			......++++
			writing new private key to 'autofeat3-tge.com.key'
			-----
			You are about to be asked to enter information that will be incorporated
			into your certificate request.
			What you are about to enter is what is called a Distinguished Name or a DN.
			There are quite a few fields but you can leave some blank
			For some fields there will be a default value,
			If you enter '.', the field will be left blank.
			-----
			Country Name (2 letter code) [XX]:IN
			State or Province Name (full name) []:KA
			Locality Name (eg, city) [Default City]:BLR
			Organization Name (eg, company) [Default Company Ltd]:Ecorg
			Organizational Unit Name (eg, section) []:Automation
			Common Name (eg, your name or your server's hostname) []:www.autofeat3-tge.com
			Email Address []:<redacted-email>
			[root@autofeat3-tge ssl]#

			[root@autofeat3-tge ssl]# ll
			total 8
			-rw-r--r--  1 root root 2204 Aug  1 00:34 autofeat3-tge.com.crt
			-rw-------  1 root root 3268 Aug  1 00:33 autofeat3-tge.com.key
			lrwxrwxrwx. 1 root root   16 Jun 16  2020 certs -> ../pki/tls/certs
			[root@autofeat3-tge ssl]#

Step #4 : copy ssl certifucates to certs from where http/https servers access  during startup

			[root@autofeat3-tge ssl]# cp autofeat3-tge.com.* /etc/pki/tls/certs/
			[root@autofeat3-tge ssl]#
			[root@autofeat3-tge ssl]#

Step #5 : modify the ssl.conf file in the path "/etc/httpd/conf.d" with correct key and certificates file names generated as above in step 3

			[root@autofeat3-tge certs]# cd /etc/httpd/conf.d

			[root@autofeat3-tge conf.d]# ll
			total 28
			-rw-r--r-- 1 root root 2893 Aug 25  2020 autoindex.conf
			-rw-r--r-- 1 root root  400 Aug 25  2020 README
			-rw-r--r-- 1 root root 9745 Aug  2 03:45 ssl.conf <<<<<<<<<<<<<<<<<<<<<<<<<<<<<< this file
			-rw-r--r-- 1 root root 1252 Aug 25  2020 userdir.conf
			-rw-r--r-- 1 root root  575 Aug 25  2020 welcome.conf

			[root@autofeat3-tge conf.d]# cat ssl.conf
			#
			# When we also provide SSL we have to listen to the
			# standard HTTPS port in addition.
			#
			Listen 443 https

			##
			##  SSL Global Context
			##
			##  All SSL configuration in this context applies both to
			##  the main server and all SSL-enabled virtual hosts.
			##

			#   Pass Phrase Dialog:
			#   Configure the pass phrase gathering process.
			#   The filtering dialog program (`builtin' is a internal
			#   terminal dialog) has to provide the pass phrase on stdout.
			SSLPassPhraseDialog exec:/usr/libexec/httpd-ssl-pass-dialog

			#   Inter-Process Session Cache:
			#   Configure the SSL Session Cache: First the mechanism
			#   to use and second the expiring timeout (in seconds).
			SSLSessionCache         shmcb:/run/httpd/sslcache(512000)
			SSLSessionCacheTimeout  300

			#   Pseudo Random Number Generator (PRNG):
			#   Configure one or more sources to seed the PRNG of the
			#   SSL library. The seed data should be of good random quality.
			#   WARNING! On some platforms /dev/random blocks if not enough entropy
			#   is available. This means you then cannot use the /dev/random device
			#   because it would lead to very long connection times (as long as
			#   it requires to make more entropy available). But usually those
			#   platforms additionally provide a /dev/urandom device which doesn't
			#   block. So, if available, use this one instead. Read the mod_ssl User
			#   Manual for more details.
			SSLRandomSeed startup file:/dev/urandom  256
			SSLRandomSeed connect builtin
			#SSLRandomSeed startup file:/dev/random  512
			#SSLRandomSeed connect file:/dev/random  512
			#SSLRandomSeed connect file:/dev/urandom 512

			#
			# Use "SSLCryptoDevice" to enable any supported hardware
			# accelerators. Use "openssl engine -v" to list supported
			# engine names.  NOTE: If you enable an accelerator and the
			# server does not start, consult the error logs and ensure
			# your accelerator is functioning properly.
			#
			SSLCryptoDevice builtin
			#SSLCryptoDevice ubsec

			##
			## SSL Virtual Host Context
			##

			<VirtualHost _default_:443>

			# General setup for the virtual host, inherited from global configuration
			#DocumentRoot "/var/www/html"
			#ServerName www.example.com:443
			ServerName www.autofeat3-tge.com <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< check this
			ServerAlias autofeat3-tge.com <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< check this

			# Use separate log files for the SSL virtual host; note that LogLevel
			# is not inherited from httpd.conf.
			ErrorLog logs/ssl_error_log
			TransferLog logs/ssl_access_log
			LogLevel warn

			#   SSL Engine Switch:
			#   Enable/Disable SSL for this virtual host.
			SSLEngine on

			#   List the protocol versions which clients are allowed to connect with.
			#   The OpenSSL system profile is configured by default.  See
			#   update-crypto-policies(8) for more details.
			#SSLProtocol all -SSLv3
			#SSLProxyProtocol all -SSLv3

			#   User agents such as web browsers are not configured for the user's
			#   own preference of either security or performance, therefore this
			#   must be the prerogative of the web server administrator who manages
			#   cpu load versus confidentiality, so enforce the server's cipher order.
			SSLHonorCipherOrder on

			#   SSL Cipher Suite:
			#   List the ciphers that the client is permitted to negotiate.
			#   See the mod_ssl documentation for a complete list.
			#   The OpenSSL system profile is configured by default.  See
			#   update-crypto-policies(8) for more details.
			SSLCipherSuite PROFILE=SYSTEM
			SSLProxyCipherSuite PROFILE=SYSTEM

			#   Point SSLCertificateFile at a PEM encoded certificate.  If
			#   the certificate is encrypted, then you will be prompted for a
			#   pass phrase.  Note that restarting httpd will prompt again.  Keep
			#   in mind that if you have both an RSA and a DSA certificate you
			#   can configure both in parallel (to also allow the use of DSA
			#   ciphers, etc.)
			#   Some ECC cipher suites (http://www.ietf.org/rfc/rfc4492.txt)
			#   require an ECC certificate which can also be configured in
			#   parallel.
			#SSLCertificateFile /etc/pki/tls/certs/localhost.crt
			SSLCertificateFile /etc/pki/tls/certs/autofeat3-tge.com.crt <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< check this

			#   Server Private Key:
			#   If the key is not combined with the certificate, use this
			#   directive to point at the key file.  Keep in mind that if
			#   you've both a RSA and a DSA private key you can configure
			#   both in parallel (to also allow the use of DSA ciphers, etc.)
			#   ECC keys, when in use, can also be configured in parallel
			#SSLCertificateKeyFile /etc/pki/tls/private/localhost.keyi
			SSLCertificateKeyFile /etc/pki/tls/certs/autofeat3-tge.com.key <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< check this

			#   Server Certificate Chain:
			#   Point SSLCertificateChainFile at a file containing the
			#   concatenation of PEM encoded CA certificates which form the
			#   certificate chain for the server certificate. Alternatively
			#   the referenced file can be the same as SSLCertificateFile
			#   when the CA certificates are directly appended to the server
			#   certificate for convenience.
			#SSLCertificateChainFile /etc/pki/tls/certs/server-chain.crt

			#   Certificate Authority (CA):
			#   Set the CA certificate verification path where to find CA
			#   certificates for client authentication or alternatively one
			#   huge file containing all of them (file must be PEM encoded)
			#SSLCACertificateFile /etc/pki/tls/certs/ca-bundle.crt

			#   Client Authentication (Type):
			#   Client certificate verification type and depth.  Types are
			#   none, optional, require and optional_no_ca.  Depth is a
			#   number which specifies how deeply to verify the certificate
			#   issuer chain before deciding the certificate is not valid.
			#SSLVerifyClient require
			#SSLVerifyDepth  10

			#   Access Control:
			#   With SSLRequire you can do per-directory access control based
			#   on arbitrary complex boolean expressions containing server
			#   variable checks and other lookup directives.  The syntax is a
			#   mixture between C and Perl.  See the mod_ssl documentation
			#   for more details.
			#<Location />
			#SSLRequire (    %{SSL_CIPHER} !~ m/^(EXP|NULL)/ \
			#            and %{SSL_CLIENT_S_DN_O} eq "Snake Oil, Ltd." \
			#            and %{SSL_CLIENT_S_DN_OU} in {"Staff", "CA", "Dev"} \
			#            and %{TIME_WDAY} >= 1 and %{TIME_WDAY} <= 5 \
			#            and %{TIME_HOUR} >= 8 and %{TIME_HOUR} <= 20       ) \
			#           or %{REMOTE_ADDR} =~ m/^192\.76\.162\.[0-9]+$/
			#</Location>

			#   SSL Engine Options:
			#   Set various options for the SSL engine.
			#   o FakeBasicAuth:
			#     Translate the client X.509 into a Basic Authorisation.  This means that
			#     the standard Auth/DBMAuth methods can be used for access control.  The
			#     user name is the `one line' version of the client's X.509 certificate.
			#     Note that no password is obtained from the user. Every entry in the user
			#     file needs this password: `<redacted>'.
			#   o ExportCertData:
			#     This exports two additional environment variables: SSL_CLIENT_CERT and
			#     SSL_SERVER_CERT. These contain the PEM-encoded certificates of the
			#     server (always existing) and the client (only existing when client
			#     authentication is used). This can be used to import the certificates
			#     into CGI scripts.
			#   o StdEnvVars:
			#     This exports the standard SSL/TLS related `SSL_*' environment variables.
			#     Per default this exportation is switched off for performance reasons,
			#     because the extraction step is an expensive operation and is usually
			#     useless for serving static content. So one usually enables the
			#     exportation for CGI and SSI requests only.
			#   o StrictRequire:
			#     This denies access when "SSLRequireSSL" or "SSLRequire" applied even
			#     under a "Satisfy any" situation, i.e. when it applies access is denied
			#     and no other module can change it.
			#   o OptRenegotiate:
			#     This enables optimized SSL connection renegotiation handling when SSL
			#     directives are used in per-directory context.
			#SSLOptions +FakeBasicAuth +ExportCertData +StrictRequire
			<FilesMatch "\.(cgi|shtml|phtml|php)$">
				SSLOptions +StdEnvVars
			</FilesMatch>
			<Directory "/var/www/cgi-bin">
				SSLOptions +StdEnvVars
			</Directory>

			#   SSL Protocol Adjustments:
			#   The safe and default but still SSL/TLS standard compliant shutdown
			#   approach is that mod_ssl sends the close notify alert but doesn't wait for
			#   the close notify alert from client. When you need a different shutdown
			#   approach you can use one of the following variables:
			#   o ssl-unclean-shutdown:
			#     This forces an unclean shutdown when the connection is closed, i.e. no
			#     SSL close notify alert is sent or allowed to be received.  This violates
			#     the SSL/TLS standard but is needed for some brain-dead browsers. Use
			#     this when you receive I/O errors because of the standard approach where
			#     mod_ssl sends the close notify alert.
			#   o ssl-accurate-shutdown:
			#     This forces an accurate shutdown when the connection is closed, i.e. a
			#     SSL close notify alert is sent and mod_ssl waits for the close notify
			#     alert of the client. This is 100% SSL/TLS standard compliant, but in
			#     practice often causes hanging connections with brain-dead browsers. Use
			#     this only for browsers where you know that their SSL implementation
			#     works correctly.
			#   Notice: Most problems of broken clients are also related to the HTTP
			#   keep-alive facility, so you usually additionally want to disable
			#   keep-alive for those clients, too. Use variable "nokeepalive" for this.
			#   Similarly, one has to force some clients to use HTTP/1.0 to workaround
			#   their broken HTTP/1.1 implementation. Use variables "downgrade-1.0" and
			#   "force-response-1.0" for this.
			BrowserMatch "MSIE [2-5]" \
					 nokeepalive ssl-unclean-shutdown \
					 downgrade-1.0 force-response-1.0

			#   Per-Server Logging:
			#   The home of a custom SSL log file. Use this when you want a
			#   compact non-error SSL logfile on a virtual host basis.
			CustomLog logs/ssl_request_log \
					  "%t %h %{SSL_PROTOCOL}x %{SSL_CIPHER}x \"%r\" %b"

			</VirtualHost>

			[root@autofeat3-tge conf.d]#


Step #6 :Download and install  google-chrome browser

			[root@autofeat3-tge conf.d]# wget https://dl.google.com/linux/direct/google-chrome-stable_current_x86_64.rpm
			--2023-08-01 00:40:40--  https://dl.google.com/linux/direct/google-chrome-stable_current_x86_64.rpm
			Resolving dl.google.com (dl.google.com)... <redacted-ip>, <redacted-ip>
			Connecting to dl.google.com (dl.google.com)|<redacted-ip>|:443... connected.
			HTTP request sent, awaiting response... 200 OK
			Length: 100865092 (96M) [application/x-rpm]
			Saving to: ‘google-chrome-stable_current_x86_64.rpm’

			google-chrome-stable_cu 100%[============================>]  96.19M   108MB/s    in 0.9s

			2023-08-01 00:40:50 (108 MB/s) - ‘google-chrome-stable_current_x86_64.rpm’ saved [100865092/100865092]



			[root@autofeat3-tge conf.d]# ll
			total 98532
			-rw-r--r-- 1 root root      2893 Aug 25  2020 autoindex.conf
			-rw-r--r-- 1 root root 100865092 Jul 24 21:13 google-chrome-stable_current_x86_64.rpm
			-rw-r--r-- 1 root root       400 Aug 25  2020 README
			-rw-r--r-- 1 root root      9747 Aug  1 00:40 ssl.conf
			-rw-r--r-- 1 root root      1252 Aug 25  2020 userdir.conf
			-rw-r--r-- 1 root root       575 Aug 25  2020 welcome.conf

			[root@autofeat3-tge conf.d]# mv google-chrome-stable_current_x86_64.rpm /root/Downloads/
			[root@autofeat3-tge conf.d]# cd
			[root@autofeat3-tge ~]# cd Downloads/
			[root@autofeat3-tge Downloads]# ll
			total 98504
			-rw-r--r-- 1 root root 100865092 Jul 24 21:13 google-chrome-stable_current_x86_64.rpm

			[root@autofeat3-tge Downloads]# yum install ./google-chrome-stable_current_x86_64.rpm
			Last metadata expiration check: 0:18:45 ago on Tue 01 Aug 2023 12:23:52 AM PDT.
			Dependencies resolved.
			=============================================================================================
			 Package                     Architecture  Version                 Repository           Size
			=============================================================================================
			Installing:
			 google-chrome-stable        x86_64        115.0.5790.110-1        @commandline         96 M
			Installing dependencies:
			 liberation-fonts            noarch        1:2.1.3-1.fc32          updates             8.1 k

			Transaction Summary
			=============================================================================================
			Install  2 Packages

			Total size: 96 M
			Total download size: 8.1 k
			Installed size: 309 M
			Is this ok [y/N]: y
			Downloading Packages:
			liberation-fonts-2.1.3-1.fc32.noarch.rpm                      35 kB/s | 8.1 kB     00:00
			---------------------------------------------------------------------------------------------
			Total                                                        948  B/s | 8.1 kB     00:08
			Running transaction check
			Transaction check succeeded.
			Running transaction test
			Transaction test succeeded.
			Running transaction
			  Preparing        :                                                                     1/1
			  Installing       : liberation-fonts-1:2.1.3-1.fc32.noarch                              1/2
			  Running scriptlet: google-chrome-stable-115.0.5790.110-1.x86_64                        2/2
			  Installing       : google-chrome-stable-115.0.5790.110-1.x86_64                        2/2
			  Running scriptlet: google-chrome-stable-115.0.5790.110-1.x86_64                        2/2
			error: can't create transaction lock on /var/lib/rpm/.rpm.lock (Resource temporarily unavailable)
			error: /tmp/google.sig.bE0BxS: key 1 import failed.
			error: can't create transaction lock on /var/lib/rpm/.rpm.lock (Resource temporarily unavailable)
			error: /tmp/google.sig.bE0BxS: key 2 import failed.

			  Verifying        : liberation-fonts-1:2.1.3-1.fc32.noarch                              1/2
			  Verifying        : google-chrome-stable-115.0.5790.110-1.x86_64                        2/2

			Installed:
			  google-chrome-stable-115.0.5790.110-1.x86_64     liberation-fonts-1:2.1.3-1.fc32.noarch

			Complete!
			[root@autofeat3-tge Downloads]#
			[root@autofeat3-tge Downloads]#

Step #7 :Run the chrome on ESXI autofeat3-TGE in background with below command to check if its working and leave it running

			[root@autofeat3-tge Downloads]# google-chrome --no-sandbox &


Step #8 :Finally Enable the Http service on TGE .Command =  " service httpd start"

			[root@autofeat3-tge conf.d]# service httpd start
			Redirecting to /bin/systemctl start httpd.service
			[root@autofeat3-tge conf.d]#


			[root@autofeat3-tge ~]# ps -aef | grep http
			root         865       1  0 03:50 ?        00:00:00 /usr/sbin/httpd -DFOREGROUND
			apache       881     865  0 03:50 ?        00:00:00 /usr/sbin/httpd -DFOREGROUND
			apache       882     865  0 03:50 ?        00:00:00 /usr/sbin/httpd -DFOREGROUND
			apache       883     865  0 03:50 ?        00:00:00 /usr/sbin/httpd -DFOREGROUND
			apache       884     865  0 03:50 ?        00:00:00 /usr/sbin/httpd -DFOREGROUND
			apache      1107     865  0 03:50 ?        00:00:00 /usr/sbin/httpd -DFOREGROUND
			root        1286    1246  0 03:51 pts/0    00:00:00 grep --color=auto http
			[root@autofeat3-tge ~]#

Step #9 :	If you want the service to start automatically at boot time, use the following command:
			# systemctl enable httpd.service


