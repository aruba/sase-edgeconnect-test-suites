import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import os

#@test(groups = ["systemtest_dhcp", "dhcp_client", "dhcp_client_compact_reg", "test_02_dhcp_client_setup"], enabled=False)
pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.dhcp_client_compact_reg,
    pytest.mark.test_02_dhcp_client_setup
]
class test02dhcpclientsetup(SystemVxoaDhcpClientTemp, TestCase):
    """

    """
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        [s.execute('logging local info') for s in self.spsessions]
        self.tgs = createSpecificTgInfos(["tga", "tgb"])
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wanemsessions = [createWanemCliSession(), createWanemCliSession(1)]


    def test_02_dhcp_client_setup(self):
        self.step.genStep("create vlan subinterfaces on tg and wanem")
        self.restoreVlanOnWanemandTGs()
        self.configVlanOnWanemandTGs()

    def restoreVlanOnWanemandTGs(self):
        self.step.genStep("Delete WAN sub-interfaces with VLANs on WANEM1.")
        self.wanemsessions[0].execute("vconfig rem eth2 10")
        self.wanemsessions[1].execute("vconfig rem eth2 11")
        self.tgs[1]["tgsess"].execute("vconfig rem eth1 21")
        self.tgs[1]["tgsess"].execute("vconfig rem eth1 22")

    def configVlanOnWanemandTGs(self):
        self.step.genStep("Create WAN sub-interfaces with VLANs on WANEM1.")
        self.wanemsessions[0].execute("vconfig add eth2 10")
        self.wanemsessions[0].execute(("ifconfig eth2.10 " + lab_credentials.get('ip_2277') + " netmask 255.255.255.0 broadcast " + lab_credentials.get('ip_2279') + " up"))
        self.wanemsessions[1].execute("vconfig add eth2 11")
        self.wanemsessions[1].execute(("ifconfig eth2.11 " + lab_credentials.get('ip_2280') + " netmask 255.255.255.0 broadcast " + lab_credentials.get('ip_2281') + " up"))
        self.tgs[1]["tgsess"].execute('vconfig add eth1 21')
        self.tgs[1]["tgsess"].execute(('ifconfig eth1.21 ' + lab_credentials.get('ip_1476') + ' netmask 255.255.255.0 broadcast ' + lab_credentials.get('ip_1479') + ' up'))
        self.tgs[1]["tgsess"].execute('vconfig add eth1 22')
        self.tgs[1]["tgsess"].execute(('ifconfig eth1.22 ' + lab_credentials.get('ip_1568') + ' netmask 255.255.255.0 broadcast ' + lab_credentials.get('ip_1571') + ' up'))

