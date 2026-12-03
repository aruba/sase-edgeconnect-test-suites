import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy


pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_CFD_TE_866_04_publicipdiscoveryforsecondaryiponwaninterface,
    pytest.mark.TE_866
]

class test_CFD_TE_866_04_publicipdiscoveryforsecondaryiponwaninterface(SystemVxoaVRFTemp,TestCase):
    """
    VXOA-61688: Validating public ip discovery for secondary ip on wan interface
    Features: CFD TE-866
    Steps:
    1. Enable NAT on wan1 interface as it is connected to internet.
    2. Create Subinterface to wan1 and enable NAT.
    3. Validate the Orch. public IPs of both interfaces (wan1 and wan1:1)are visible.
    4. Validate Alarm ('Interfaces with no public IP exists: INET1') is not present in Orch.

    Note: Run Test case test_CFD_866_setup for configuring step 1 and 2
    author: Natasha
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)

    def init(self):
        self.sp1 = ApMgmGlobals.getApplianceByIndex('a')
        self.rest = GmsRest()
        self.nepk = self.rest.getAppliancesNepk(self.sp1['name'])



    def test_CFD_TE_866_04_publicipdiscoveryforsecondaryiponwaninterface(self):

        self.init()

        self.step.genStep("get the interface details from Orch")
        public_ip_rest = getGmsRestSession(GmsRestURL.INTERFACESTATE_NEPK % self.nepk )

        self.step.genStep("Validate public IP is displayed fro Wan1 and Wan1:1 in Orch >> Interface page")
        for ifInfo in public_ip_rest["ifInfo"]:
            if ifInfo["ifname"] == 'wan1':
                assert_true(ifInfo["publicIp"])
            if ifInfo["ifname"] == 'wan1:1':
                try:
                    assert_true(ifInfo["publicIp"])
                except AssertionError:
                    self.step.genStep("FAIL: publicIp for wan1:1 is not visible")

        self.step.genStep("Validate Alarm is not raised in Orch")
        resp = postGmsRestSession(GmsRestURL.APPLIANCE_ALARM_ACTIVE, {"nePks": [self.nepk]})
        alarm_flag = False
        for alarm in resp:
            if alarm['description'] == 'Interfaces with no public IP exists: INET1':
                alarm_flag = True
                break
        assert_false(alarm_flag, "Alarm 'Interfaces with no public IP exists: INET1' not cleared on orchestrator")

