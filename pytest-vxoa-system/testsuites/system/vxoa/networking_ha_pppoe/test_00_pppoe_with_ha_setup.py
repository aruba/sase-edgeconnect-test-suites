import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.system_mega_tun_helpers import *
from testsuites.system.common.system_helpers import *
from testsuites.system.common.Flowlib import *
import re
import pprint
import time

pytestmark = [
    pytest.mark.systemtest_TE1020,
    pytest.mark.networking_pppoe_ha,
    pytest.mark.test_00_pppoe_with_ha_setup
]
class Test00PPPoEWithHaSetup(SystemVxoaHaPppoeTemp, TestCase):
    """
    Setup :
    Configure VRRP bw the appliances ecva1 & ecva2 on lan0 interface.
    Configure Edge-HA in ecva1 & ecva2.
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        for label in self.wan_labels:
            self.create_label(type="wan", name=label)
        self.wan_label_ids = self.get_label_id(self.wan_labels)
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[0], lable=self.wan_labels[2], type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[0], lable=self.wan_labels[0], type="wan")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[1], lable=self.wan_labels[3], type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[1], lable=self.wan_labels[1], type="wan")
        self.step.genInfo("Configure HA bw the appliances: {}".format(self.sp_name))

    def test_00_pppoe_with_ha_setup(self):
        self.configVRRP()
        self.configureHA()
