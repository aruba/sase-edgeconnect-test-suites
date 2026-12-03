import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_absolute_min_bandwidth_upgrade_from_816_to_817,
    pytest.mark.skip()
]
class TestShaperAbsoluteMinBandwidthUpgradeFrom816To817(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32481: Upgrade from 8.1.6 to 8.1.7 and verify shaper Min Abs BW
    Bug: VXOA-49939: Upgrade from 8.1.6 to 8.2.0, appliance will be broken
    author: yizhang
    """
    def init(self):
        self.direction = 'outbound'
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '2', '3', '4', '5']
        self.min_bw_pc = [10, 20, 30, 20, 10]
        self.min_bw_abs = [2500, 4500, 5000, 4500, 2500]

    def getExpBW(self):
        bw1 = max(self.max_bw * self.min_bw_pc[0] / 100, self.min_bw_abs[0]) #2500
        bw2 = max(self.max_bw * self.min_bw_pc[1] / 100, self.min_bw_abs[1]) #4500
        bw3 = max(self.max_bw * self.min_bw_pc[2] / 100, self.min_bw_abs[2]) #6000
        bw4 = max(self.max_bw * self.min_bw_pc[3] / 100, self.min_bw_abs[3]) #4500
        bw5 = self.max_bw - bw1 - bw2 - bw3 - bw4 #2500

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5]

    def test_shaper_absolute_min_bandwidth_upgrade_from_816_to_817(self):
        self.init_version = getApplianceVersion(self.spsessions[0], 'full')
        self.installImage(self.spsessions[0], ("http://mi3/builds/releases/" + lab_credentials.get('ip_0329') + "_67090/image-" + lab_credentials.get('ip_0329') + "_67090.zip"), fresh_install=True)
        self.installImage(self.spsessions[0], ("http://mi3/builds/releases/" + lab_credentials.get('ip_0347') + "_74871/image-" + lab_credentials.get('ip_0347') + "_74871.zip"), fresh_install=False)
        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.systemVxoaShaperTemp()

    def restore(self):
        self.installImage(self.spsessions[0], "http://hq-img-srv/builds/latest/image-%s.img" % self.init_version, fresh_install=True)
        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]
