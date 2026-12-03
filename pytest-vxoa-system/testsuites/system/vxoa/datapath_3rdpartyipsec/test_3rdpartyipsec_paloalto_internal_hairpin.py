import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_paloalto,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_paloalto_internal_hairpin,
    pytest.mark.skip()
]
class Test3rdPartyIpsecPaloaltoInternalHairpin(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-46596: Configure overlay preferred policy order using "Service" being on top, backhaul, local breakout, drop.  Configure hub & Spoke BIO,
    and verify branch appliance backhaul to hub; moreover, hub appliance does internal hairpin to 3rd party IPSec tunnel.
    Verify browsing works from TG behind the branch appliance.

    Disabled Palo Alto testcases from 3rd party IPsec jobs till we get license renewed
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

        self.ike_preshared_key = self.preshared_key #<redacted>
        self.ike_auth = self.ike_auth_data[0] #sha1
        self.ike_encryption = self.ike_encryption_data[0] #aes128
        self.ike_dh = self.ike_dh_data[1] #14
        self.ike_lifetime = self.ike_lifetime_data[1] #60
        self.ike_identifier_type = self.ike_identifier_type_data[1] #address
        self.ike_identifier = self.public_ip[0] #<redacted-ip>
        self.ike_mode = self.ike_mode_data[1] #main
        self.ipsec_auth = self.ipsec_auth_data[0] #sha1
        self.ipsec_encryption = self.ipsec_encryption_data[3] #aes128
        self.ipsec_pfs_enable = True
        self.ipsec_pfs = self.ipsec_pfs_data[0] #14
        self.ipsec_lifetime = self.ipsec_lifetime_data[1] #60
        self.ipsec_lifebytes = self.ipsec_lifebytes_data[1] #50

        self.remote_ip = self.drive_data['paloalto_remote_ip']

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

    def test_3rdpartyipsec_paloalto_internal_hairpin(self):
        self.systemVxoa3rdPartyIpsecInternalHairpinTemp()