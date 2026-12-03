import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.system_helpers import *
from testsuites.system.common.Flowlib import *
import re
import pprint
import time

pytestmark = [
    pytest.mark.systemtest_TE1020,
    pytest.mark.networking_pppoe_ha,
    pytest.mark.test_zz_pppoe_with_ha_teardown
]
class TestZZPPPoEeWithHaTeardown(SystemVxoaHaPppoeTemp, TestCase):
    """
    Test teardown
    Remove VRRP & edge-HA configuration on the appliances ecva1, ecva2.
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")

    def test_zz_pppoe_with_ha_teardown(self):
        self.step.genStep('UnConfigure HA')
        self.step.genStep("Deleting HA group")
        HAdetail = { }
        postGmsRestSession(GmsRestURL.HAGROUPS, HAdetail)
        time.sleep(60)
        self.step.genInfo("HA group deleted")
        self.step.genInfo("Deleting VRRP ")
        self.configVRRP(restore=True)
        self.step.genInfo("Restoring deployment in appliances: {},{}".format(self.sps[0]['name'], self.sps[1]['name']))
        self.restoreInterfaces(self.spsessions, self.sps)
