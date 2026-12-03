import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_symantec,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_symantec_internal_hairpin
]
class Test3rdPartyIpsecSymantecInternalHairpin(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-47196: Configure overlay preferred policy order using "Service" being on top, backhaul, local breakout, drop.  Configure hub & Spoke BIO,
    and verify branch appliance backhaul to hub; moreover, hub appliance does internal hairpin to 3rd party IPSec tunnel.
    Verify browsing works from TG behind the branch appliance.

    author: yizhang
    """
    def init(self):
        self.sp_id = [x for x in getGmsRestSession(GmsRestURL.APPLIANCE) if x['hostName'] == self.sps[0]['name']][0]['id']
        self.ol = {"name":self.ol_name,
                   "topology":{"topologyType":2,"hubs":[self.sp_id],"useRegions":False},
                   "match": {"overlayAcl": "{\"data\":{\"Overlay_%s\":{\"entry\":{\"1000\":{\"either_dns\":\"*baidu.com\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % self.ol_name},
                   "wanPorts":{"primary":["2"],"backup":[],"multiCrossConnect":{}},
                   "internetPolicy":{"policyList":[self.service_id[0],"backhaul_via_overlay"],"localBreakout":{"backup":[],"primary":[]}}}
        self.tg = createSpecificTgInfos(['TG2'], 'full')[0]

        self.ipsec_pfs_enable = True
        self.remote_ip = self.drive_data['symantec_remote_ip']

    def restore(self):
        self.deleteCfgSubnets(self.spsessions[0])
        self.ol = None
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        if self.beyond_87:
            # Set hub
            self.step.genStep("Restore all appliances to Role Mesh.")
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.sp_id, {"id": self.sp_id, "networkRole": 0})
        self.applyOverlay()

    def test_3rdpartyipsec_symantec_internal_hairpin(self):
        self.systemVxoa3rdPartyIpsecInternalHairpinTemp()