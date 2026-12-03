import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_enable_overlay_stickiness_verify_nat_works
]
class TestEnableOverlaySticknessVerifyNatWorks(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53393: Enable overlay stickiness and verify that NAT works
    author: Roxanne
    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip']+'/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

        list(map(lambda x: x.execute("system enforce-overlay enable"), self.spsessions))

    def configNATPool(self, sp):
        pass

    def test_enable_overlay_stickiness_verify_nat_works(self):
        self.systemVxoaBranchNatTemp()

    def createTunnels(self):
        self.step.genStep("Delete all tunnels.")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        deleteTunnel(self.spsessions)
        ol = {'name': "stickiness",
              'bondingPolicy': 1,
              'wanPorts': {'primary':['1'], 'backup': []},
              'match': {"overlayAcl":"{\"data\":{\"Overlay_stickiness\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        ol_id = self.gmsrest.addOverlay(ol)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in self.sps_name]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=ol_id)
        time.sleep(30)
        self.step.genStep("Apply this overlay to both appliances, wait for a few seconds for overlay settings ready.")
        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)
        self.tunnel_names = ["to_%s_stickiness" % self.sps_name[1]]

    def after(self):
        list(map(lambda x: x.execute("system enforce-overlay disable"), self.spsessions))
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
