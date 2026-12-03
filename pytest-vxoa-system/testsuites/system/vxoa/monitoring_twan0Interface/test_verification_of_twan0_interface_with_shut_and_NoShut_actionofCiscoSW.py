import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.TelnetTools import *
import re


pytestmark = [
    pytest.mark.twan0_ecsp,
    pytest.mark.test_verification_of_twan0_interface_with_shut_and_NoShut_actionofCiscoSW
]
class Test_verification_of_twan0_interface_with_shut_and_NoShut_actionofCiscoSW(TestCase):
    """
    VXOA-61605
    twan0 interface shut no shut action on cisco sw verify Admin up and Link Up status
    author: Natasha
    """
    def init(self):
        self.interface = 'twan0'
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.step = StepGenerator(self.__class__.__doc__)
        self.cSW = TelnetTools((lab_credentials.get('ip_2129')), 'admin', lab_credentials.get('cisco_sw_password'), '2010')
        self.cSW.TelnetOpen(unprompt="Password OK")


    def test_verification_of_twan0_interface_with_shut_and_NoShut_actionofCiscoSW(self):
        self.init()
        output = self.spsessions[0].execute("show interfaces %s" % self.interface)
        Linkup = re.findall(r'Link up:(.*)', output)[0].strip()
        AdminUp = re.findall(r'Admin up:(.*)', output)[0].strip()
        waitUntill = [120,60,5,2]
        self.step.genInfo("Verify Link Up and Admin Up status")
        if ((Linkup == "yes") and (AdminUp == "yes")):
            for i in range(len(waitUntill)):
                cSWcmd = ['config t', 'interface Ethernet 1/33', 'shut', 'exit', 'exit']
                for x in cSWcmd:
                    ret = self.cSW.TelnetCommand(x)
                    if x == 'shut':
                        time.sleep(waitUntill[i])
                        self.cSW.TelnetCommand('no shut')
                        time.sleep(10)
                        output = self.spsessions[0].execute("show interfaces %s" % self.interface)
                        Linkup = re.findall(r'Link up:(.*)', output)[0].strip()
                        AdminUp = re.findall(r'Admin up:(.*)', output)[0].strip()
                        if Linkup == "yes" and AdminUp == "yes":
                            continue
                        else:
                            raise Exception("twan0 interface is not up in time %s." % waitUntill[i] )
        elif Linkup == "no" and AdminUp == "yes":
            raise Exception("twan0 interface is not up.")


    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            list(map(lambda x: x.close(), self.spsessions))
            self.cSW.TelnetClose()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)