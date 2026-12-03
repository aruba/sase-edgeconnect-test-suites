import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_CFD_TE_866_06_teardown,
    pytest.mark.TE_866
]

class test_CFD_TE_866_06_teardown(SystemVxoaVRFTemp,TestCase):
    """
    VXOA-61932:
    Features: CFD TE-866
    Steps:
    1. Enable NAT on wan1 interface as it is connected to internet.
    2. Create Subinterface to wan1 and enable NAT.

    author: Natasha
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)

    def init(self):
        self.vrf_init()
        self.sp1 = ApMgmGlobals.getApplianceByIndex('a')
        self.spsession = ApplianceSession(self.sp1)

        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.ip = self.tb_para['SP1_wan1_SUBIP']
        self.wanNexthop = self.tb_para['SP1_wan1_nexthop']


    def enabledisableNATFlagUnderDeployment(self,natStatus="auto"):

        self.step.genStep("Under deployment page enable NAT flag for wan1 interfaces on appliances")
        old_rest = applianceGetBySp(RestURL.DEPLOYMENT, self.sp1)
        self.old_rest = copy.deepcopy(old_rest)
        for i in range(1,len(old_rest['modeIfs'])):
            if old_rest['modeIfs'][i]['ifName'] == 'wan1':
                old_rest['modeIfs'][i]['applianceIPs'][0]['behindNAT'] = natStatus
        appliancePostBySp(RestURL.DEPLOYMENT, old_rest, self.sp1)

    def test_CFD_TE_866_06_teardown(self):
        self.init()
        self.step.genStep("Delete Sub-interface WAN1:1")
        self.del_sub_interface(self.sp1, 'wan1', self.ip)
        self.step.genStep("Disable NAT on WAN1 interface")
        self.enabledisableNATFlagUnderDeployment(natStatus='none')
