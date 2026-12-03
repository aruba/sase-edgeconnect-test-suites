This suite needs to run only on Spirent 5.27 installed Slave nodes currently slave07 has it.

Spirent Installaion:
===========================
Obtain and install Spirent from an authorized source.

Download the file ‘install_Spirent_TestCenter_Auto_Linux64_5.27.sh' and install on jenkin server/local server

Also install tclsh 8.6  and above version

Please use spirent version 5.27 & above only as lower versions are not supported by our python3 versions(Python 3.8.10) in Jenkin servers 


ENVIRONMENT VARIABLES:
=======================

export TCLLIBPATH=/home/jenkins/Downloads/Spirent_TestCenter_5.27/Spirent_TestCenter_Application_Linux
export STC_PRIVATE_INSTALL_DIR=/home/jenkins/Downloads/Spirent_TestCenter_5.27/Spirent_TestCenter_Application_Linux
export SPIRENTD_LICENSE_FILE=@<redacted-ip>
export PYTHONPATH=$PYTHONPATH:$WORKSPACE/tools
export PYTHONPATH=$PYTHONPATH:$WORKSPACE/sdwan_vm_deploy/utilities/
export PYTHONPATH=$PYTHONPATH:/home/jenkins/Downloads/Spirent_TestCenter_5.27/Spirent_TestCenter_Application_Linux/API/Python:/home/jenkins/Downloads/Spirent_TestCenter_5.27/Spirent_TestCenter_Application_Linux/HltAPI/SourceCode/hltapiForPython
export STC_TCL=/opt/ActiveTcl-8.6/bin/tclsh
export PYUNIT_TESTBED=sqa200nh
export INIT_RUN=app_version
export TESTBED_PATH=$WORKSPACE/tools

