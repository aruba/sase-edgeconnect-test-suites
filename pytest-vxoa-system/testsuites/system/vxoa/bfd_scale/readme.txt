To run these testcases in local Ubuntu VM or in Jenkins slave node we need to install Spirent TestCenter Application, v5.27.
Spirent TestCenter Application, v5.27 Linux/Ubuntu installer is available/ in below Box location.
https://<redacted-domain>/folder/151782674826?s=79a46p58rju0pbc3hg1hf4lv180tsw4b

Copy "install_Spirent_TestCenter_Auto_Linux64_5.27.sh" from Box to /home/jenkins/Downloads/ in Ubuntu VM and execute the below command to install
./install_Spirent_TestCenter_Auto_Linux64_5.27.sh

Use below config in Jenkins Build execute command:
export TCLLIBPATH=/home/jenkins/Downloads/Spirent_TestCenter_5.27/Spirent_TestCenter_Application_Linux
export STC_PRIVATE_INSTALL_DIR=/home/jenkins/Downloads/Spirent_TestCenter_5.27/Spirent_TestCenter_Application_Linux
export SPIRENTD_LICENSE_FILE=@<redacted-ip>
export PYTHONPATH=$PYTHONPATH:$WORKSPACE/tools
export PYTHONPATH=$PYTHONPATH:/home/jenkins/Downloads/Spirent_TestCenter_5.27/Spirent_TestCenter_Application_Linux/API/Python:/home/jenkins/Downloads/Spirent_TestCenter_5.27/Spirent_TestCenter_Application_Linux/HltAPI/SourceCode/hltapiForPython
export STC_TCL=/opt/ActiveTcl-8.6/bin/tclsh

Set below environment variables in Pycharm
PYTHONPATH: /home/jenkins/svn/test_tools/:/home/jenkins/Downloads/Spirent_TestCenter_5.27/Spirent_TestCenter_Application_Linux/HltAPI/SourceCode/hltapiForPython/
SPIRENTD_LICENSE_FILE: @<redacted-ip>
STC_PRIVATE_INSTALL_DIR: /home/jenkins/Downloads/Spirent_TestCenter_5.27/Spirent_TestCenter_Application_Linux
STC_TCL: /opt/ActiveTcl-8.6/bin/tclsh
TCLLIBPATH: /home/jenkins/Downloads/Spirent_TestCenter_5.27/Spirent_TestCenter_Application_Linux

Note:
1. If ActiveTcl is not available by default in Ubuntu VM, please install it.
2. For local run: To be able to connect to Spirent, use Aruba VIA VPN and profile via3.arubanetworks.com

