import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import UpgradeAppliance

pytestmark = [
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_absolute_max_bandwidth_between_816_and_817,
    pytest.mark.skip()
]
class TestShaperAbsoluteMaxBandwidthBetween816And817(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32544: Verify shaper between 8.1.6 and 8.1.7 appliance
    Bug: VXOA-49939: Upgrade from 8.1.6 to 8.2.0, appliance will be broken
    author: yizhang
    """
    def init(self):
        self.direction = 'outbound'
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '2', '3', '4', '5']
        self.max_bw_pc = [100, 100, 10, 80, 50]
        self.max_bw_abs = [3500, 3000, 4000, 2000, 2500]
        self.min_bw_pc = [100, 100, 100, 100, 100]

    def getExpBW(self):
        bw1 = min(self.max_bw * self.max_bw_pc[0] / 100, self.max_bw_abs[0])  # 3500
        bw2 = min(self.max_bw * self.max_bw_pc[1] / 100, self.max_bw_abs[1])  # 3000
        bw3 = min(self.max_bw * self.max_bw_pc[2] / 100, self.max_bw_abs[2])  # 2000
        bw4 = min(self.max_bw * self.max_bw_pc[3] / 100, self.max_bw_abs[3])  # 2000
        bw5 = min(self.max_bw * self.max_bw_pc[4] / 100, self.max_bw_abs[4])  # 2500

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5]

    def test_shaper_absolute_max_bandwidth_between_816_and_817(self):
        self.init_version = getApplianceVersion(self.spsessions[0], 'full')
        self.installImage(self.spsessions[1], ("http://mi3/builds/releases/" + lab_credentials.get('ip_0329') + "_67090/image-" + lab_credentials.get('ip_0329') + "_67090.zip"), fresh_install=True)
        self.installImage(self.spsessions[0], ("http://mi3/builds/releases/" + lab_credentials.get('ip_0347') + "_74871/image-" + lab_credentials.get('ip_0347') + "_74871.zip"), fresh_install=True)
        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        sps_tmp = list(self.sps)
        self.sps = [sps_tmp[0]]
        self.systemVxoaShaperTemp()
        self.sps = sps_tmp

    def restore(self):
        self.tb = GmsTestGlobals.getTestbed().name
        UpgradeAppliance.main(['', '-t', self.tb, '-b', self.init_version])
        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]
