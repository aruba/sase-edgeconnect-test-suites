import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_internal_hairpin_udp
]
class Test3rdPartyIpsecZscalerInternalHairpinUdp(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-47834: Configure overlay preferred policy order using "Service" being on top, backhaul, local breakout, drop.
    Configure hub & Spoke BIO, and verify branch appliance backhaul to hub; moreover, hub appliance does internal hairpin
    to 3rd party IPSec tunnel. Verify browsing works from TG behind the branch appliance.

    author: yizhang
    """
    def init(self):
        self.sp_id = [x for x in getGmsRestSession(GmsRestURL.APPLIANCE) if x['hostName'] == self.sps[0]['name']][0]['id']
        self.ol = {"name":self.ol_name,
                   "topology":{"topologyType":2,"hubs":[self.sp_id],"useRegions":False},
                   "match": {"overlayAcl": "{\"data\":{\"Overlay_%s\":{\"entry\":{\"1000\":{\"protocol\":\"udp\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % self.ol_name},
                   "wanPorts": {"primary": ["2"], "backup": [], "multiCrossConnect": {}},
                   "internetPolicy":{"policyList":[self.service_id[0],"backhaul_via_overlay"],"localBreakout":{"backup":[],"primary":[]}}}
        self.tg = createSpecificTgInfos(['TG2'], 'full')[0]
        self.port = '53'
        self.ipsec_encryption = self.ipsec_encryption_data[0]  # null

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

    def sendFlows(self):
        self.step.genStep("Send udp traffic: nslookup www.yahoo.com 8.8.8.8.")
        self.tg['tgsess'].execute(("nohup nslookup www.yahoo.com " + lab_credentials.get('ip_0385') + " > nslookup_output.txt &"))
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def abortFlows(self):
        self.step.genStep("Stop the traffic.")
        self.tg['tgsess'].execute("killall -9 nslookup")
        self.spsessions[0].execute("active-flows reset-all")

    def after(self):
        self.step.genStep("Verify the output of nslookup.")
        output = self.tg['tgsess'].execute("cat nslookup_output.txt")
        self.step.genInfo("Output of nslookup: %s." % output)
        assert_true(re.findall(r"Name:.*yahoo.com.*\s*Address:.*[\d.]*", output))

    def test_3rdpartyipsec_zscaler_internal_hairpin_udp(self):
        self.systemVxoa3rdPartyIpsecInternalHairpinTemp()
