import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import re
import os


pytestmark = [
    pytest.mark.test_CFD_TE_965_openssl_bad_cert_parsing_infinite_loop
]
class TestCFDTE965opensslbadcertparsinginfiniteloop(SystemVxoaTemp, TestCase):
    """
    VXOA-61435: CFD_TE_965 Test case to reproduce the issue VXOA-61264 ,parsing bad cert file hangs the appliances and cpu gets 100% utilised
    author: shankar
    Supported version:<redacted-ip>,<redacted-ip>,<redacted-ip>,<redacted-ip>
    Feature:openssl
    
    Steps:
    Problem: 

1) Parse bad cert file using openssl command
2) check cpu utilisation doesnt exceed 90% and appliance doesnt hang


Steps:

1. copy bad cert file from the git repo #https://github.com/drago-96/CVE-2022-0778.git# (cert.der.new file to appliance spsshell) .
2. execute command -- openssl x509 -in cert.der.new -inform DER -text -noout & -- to parse bad cert file.
3. enter top command and check cpu utilisation is not 90%
4. reconnect appliance to check it doesnt hang.
    """

    def setUp(self):
        self.base_init()
        # self.drive_data_VXOA_56117 = LoadDriveData.getDriveData(
        #     os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata_VXOA_56117.csv")
        self.sps_name=['autovrf2-ecvd']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        logger.info(self.sps)


    def test_CFD_TE_965_openssl_bad_cert_parsing_infinite_loop_cpu_usage(self):
        self.step.genStep("switch to spsshell session and copy cert.der.new to /var/home/root dir")
        app_ip=self.sps[0]["mgmt_addr"]
        cwd = os.getcwd().split("/")
        full_path = "/".join(cwd[:len(cwd)])
        path=full_path+"/testsuites/system/vxoa/CFD_Automation/cert.der.new"
        cmd="sshpass -p "+"admin"+" scp -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no "+path+" admin@"+app_ip+":/var/home/root"
        logger.info(cmd)
        os.system(cmd)
        time.sleep(5)
        applianceCliToShell(self.spsessions[0])
        files = self.spsessions[0].execute("ls")
        logger.info(files)
        self.step.genStep("execute open ssl command with bad cert file parsing")
        self.spsessions[0].execute("openssl x509 -in cert.der.new -inform DER -text -noout &")
        time.sleep(10)
        self.step.genStep("verify cpu usage using mpstat command and check idle cpu usage")
        top = self.spsessions[0].execute("mpstat -P ALL 2 3 | awk '{print $12}'")
        x = re.findall(r'\d+\.\d+', top)
        for i in x:
            if float(i) < 10:
                raise Exception("CPU usage exceeded 90 % in one of the cpu")

        self.step.genStep("verify spsession is active and no hang issue")
        applianceShellToCli(self.spsessions[0])
        self.spsessions = [ApplianceSession(x) for x in self.sps]



    def tearDown(self):
        try:
            list(map(lambda x: x.close(), self.allspsessions))
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


