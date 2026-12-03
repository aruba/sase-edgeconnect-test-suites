import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc_domain,
    pytest.mark.test_avc_no_acl_qos_traffic_to_overlay_tunnel
]
class TestAVCNoAclQosTrafficToOverlayTunnel(SystemVxoaOverlaysAVCDomainTemp,TestCase):
    """
    vxoa-4250:Verify QOS can be used to classify domain traffic to the Overlay Tunnel
    #Enter a domain name in the QOS policy, verify it can be used to classify domain traffic to the Overlay Tunnel, check CLI, logs for errors
    author: jli
    """
    def overlaysSetupAndApply(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)

        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' and apply it to appliances." % ol)
        wan_labels = self.gmsrest.getWANLabels()
        lan_labels = self.gmsrest.getLANLabels()
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]},
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [wan_labels[self.drive_data['wan_labels'][1]]]},
                "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                   "localBreakout": {"primary": [], "backup": []}},
                'overlayFallbackOption': 1}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)

    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep("Add QOS policy and select a WAN QOS options (be) on appliance %s " % (app))
            sess.execute('qos-map map1 10 match matchstr either_dns:%s' % self.domain)
            sess.execute('qos-map map1 10 set traffic-class 1 lan-qos trust-lan wan-qos %s' % self.wan_dscp_configured)
            sess.execute('qos-map map1 20 match matchstr application:dns')
            sess.execute('qos-map map1 20 set traffic-class 1 lan-qos trust-lan wan-qos %s' % self.wan_dscp_configured)
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='20000',other_app='no'))
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='QoS'))

    def test_AVCNoAclQosTrafficToOverlayTunnel(self):
        self.SystemVxoaOverlaysAVCDomainTemp()
