import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *



pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_mini,
    pytest.mark.systemtest_vxoa_zbf_harden_mode,
    pytest.mark.test_zbf_zz_wan_side_harden_mode_sdwan_traffic_allow
]
class TestZbfSDWANFlowsAllowWithHardenMode(SystemVxoaZoneBasedFirewallTemp,TestCase):
    """
    VXOA-xxx: Bring SDWAN tunnels on harden mode interface and verify flows.
    Description:Bring SDWAN tunnels on harden mode interface and verify flows.
    Testbed:

        tga------ecva ---------wanem--------ecvb------tgb
    steps:
        1.Set wan interfaces of ECVA and ECVB appliances in Harden mode
        2.Create, Apply overlay and check for the SDWAN tunnels to come up fine though appliances interfaces are in harden mode
        3.Send the traffic and verify the flows

    author: jkumar

    """

    def init(self):
        self.tgs_name = ['TG2', 'TG3']
        self.overlay="HardenMode"
        self.tunnelUpCount = 4
        self.gmsrest = GmsRest()
        self.traffic_src_sess=self.src_sess
        self.route_rx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlay)
        self.route_tx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlay)


    def before(self):
        self.spa_session.execute("system router rtr3 ip %s security-mode 1" % (self.tb_params['SP1_APPIP']))
        self.spb_session.execute("system router rtr3 ip %s security-mode 1" % (self.tb_params['SP2_APPIP']))
    def after(self):
        self.spa_session.execute("system router rtr3 ip %s security-mode 0" % (self.tb_params['SP1_APPIP']))
        self.spb_session.execute("system router rtr3 ip %s security-mode 0" % (self.tb_params['SP2_APPIP']))
    def sendTraffic(self):
        """
        Send icmp traffic
        """
        if '0' in self.ports:
            self.step.genStep("Send ping traffic, src: %s, dst: %s." % (self.src_ip, self.dst_ip))
            self.src_sess.execute("nohup ping %s > /dev/null &" % self.dst_ip)

    def test_zbf_zz_wan_side_harden_mode_sdwan_traffic_allow(self):
        self.before()
        self.create_applyOverlays()
        time.sleep(15)
        self.verifyTunnelsUpCount([self.spb_session], self.tunnelUpCount, interval=10)
        self.verifyTunnelsUpCount([self.spa_session], self.tunnelUpCount, interval=10)

        self.sendTraffic()
        time.sleep(15)
        self.verifyFlowDetail()

        self.abortTraffic()
        self.after()

    def tearDown(self):
        try:
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.abortTraffic()
            self.after()

    def create_applyOverlays(self):

        ol_business = {'name': self.overlay,
                       'wanPorts': {"primary": ['2'], "backup": []},
                       'boostTraffic': True,
                       'zoneId': 0,
                       'overlayFallbackOption': '1',
                       'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                          "localBreakout": {"primary": ["2"], "backup": []}},
                       'match': {
                           "overlayAcl": "{\"data\":{\"Overlay_HardenMode\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.addOverlay(ol_business)
        self.applyOverlays()
