import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *



pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_mini,
    pytest.mark.systemtest_vxoa_zbf_harden_mode,
    pytest.mark.test_zbf_zz_wan_side_harden_mode_sdwan_traffic_allow_passthrough_block
]
class TestZbfSDWANFlowsAllowWithHardenModePassthroughBlock(SystemVxoaZoneBasedFirewallTemp,TestCase):
    """
    TE-1348/VXOA-75953
    VXOA-xxx: Bring SDWAN tunnels on harden mode interface and verify flows.
    Description:Bring SDWAN tunnels on harden mode interface and verify flows.
     Testbed:

        tga------ecva ---------wanem--------ecvb------tgb
    steps:
    1.Set wan interface on ECVA into Harden mode
    2.Send traffic Lan to wan on ECVA from tga to tgb to be allowed on sdwan tunnel and check for flow details
    3.Initiate traffic from tga to tgb via passthrough and this should be dropped in appliance ECVA as wan interface is
    set to harden mode, check with the tcpdump as well on wanem interface for the same as well
    4.Initiate passthrough traffic from wan to lan that also should be blocked in the appliance interface set with harden mode
    Protocol icmp traffic

    author: jkumar

    """

    def init(self):
        self.tgs_name = ['TG2', 'TG3',"Wanem1"]
        self.overlay="HardenMode"
        self.tunnelUpCount = 4
        self.gmsrest = GmsRest()
        self.traffic_src_sess=self.src_sess
        self.route_rx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlay)
        self.route_tx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlay)
        self.priority = '10'
        self.wanemsession = createWanemCliSession(0)


    def before(self):
        self.spa_session.execute("system router rtr3 ip %s security-mode 1" % (self.tb_params['SP1_APPIP']))

    def after(self):
        self.spa_session.execute("system router rtr3 ip %s security-mode 0" % (self.tb_params['SP1_APPIP']))
        #list(map(lambda x: deleteRoutePolicies(x), self.spsessions))

    def sendTraffic(self):
        """
        Send icmp traffic
        """
        if '0' in self.ports:
            self.step.genStep("Send ping traffic, src: %s, dst: %s." % (self.src_ip, self.dst_ip))
            self.src_sess.execute("nohup ping %s > /dev/null &" % self.dst_ip)
    def  sendTrafficfromWanem(self):
        """
        Send icmp traffic
        """
        if '0' in self.ports:
            self.step.genStep("Send ping traffic, src: %s, dst: %s." % (self.tb_params['wanem1-eth1'],self.src_ip))
            self.wanemsession.execute("nohup ping %s -I eth1> /dev/null &" % self.src_ip)

    def createRoutePolicy(self):
        self.step.genStep("Create a route policy to navigate flow into pass-through.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (
        self.priority, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 %s set pass-through shaped" % self.priority)

    def test_zbf_zz_wan_side_harden_mode_sdwan_traffic_allow_passthrough_block(self):
        self.before()
        self.create_applyOverlays()
        time.sleep(15)
        self.verifyTunnelsUpCount([self.spb_session], self.tunnelUpCount, interval=10)
        self.verifyTunnelsUpCount([self.spa_session], self.tunnelUpCount, interval=10)
        self.sendTraffic()
        time.sleep(60)
        self.verifyFlowDetail()
        self.abortTraffic()
        self.step.genStep("passthrough traffic test and it should be blocked on ecva")
        self.createRoutePolicy()
        time.sleep(15)
        self.sendTraffic()
        time.sleep(15)
        self.verify_lan_to_wan_passtrough_traffic_block_on_wanem()
        self.abortTraffic()
        self.sendTrafficfromWanem()
        time.sleep(15)
        self.verify_wan_to_lan_passtrough_traffic_block()
        self.abortTraffic()
        self.after()

        #ping should reach wanem after harden is disabled.


    def tearDown(self):
        try:
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.abortTraffic()
            self.after()

    def verify_wan_to_lan_passtrough_traffic_block(self,allow=False):
        """
                Verify flow exits with tcpdump
                :return:
                """
        self.step.genStep("Run tcpdump on  tga: tcpdump -i eth1 src %s" % self.tb_params['wanem1-eth1'])
        self.tgs[0]['tgsess'].execute(
            "nohup /usr/sbin/tcpdump -i eth1 src %s > /tmp/tcpdump.log &" % self.tb_params['wanem1-eth1'])
        self.step.genInfo("Sleep 120 seconds.")
        time.sleep(120)
        self.step.genInfo("Abort tcpdump.")
        self.tgs[0]['tgsess'].execute("killall -9 tcpdump")
        output = self.tgs[0]['tgsess'].execute("cat /tmp/tcpdump.log")
        self.step.genInfo("Tcpdump log: %s" % output)
        assert_equal(bool(re.findall(r'IP.*%s' % self.tb_params['wanem1-eth1'], output)), allow)

    def verify_lan_to_wan_passtrough_traffic_block_on_wanem(self,allow=False):
        """
               Verify flow exits with tcpdump
               tg---ecva--- wanem(shouldn't see any tga traffic when allow False)
               :return:
        """
        self.step.genStep("Run tcpdump on wanem: tcpdump -i eth1 src %s" % self.tgs[0]['datapath_ip'])
        self.wanemsession.execute(
            "nohup /usr/sbin/tcpdump -i eth1 src %s > /tmp/tcpdump.log &" % self.tgs[0]['datapath_ip'])
        self.step.genInfo("Sleep 120 seconds.")
        time.sleep(120)
        self.step.genInfo("Abort tcpdump.")
        self.wanemsession.execute("killall -9 tcpdump")
        output = self.wanemsession.execute("cat /tmp/tcpdump.log")
        self.step.genInfo("Tcpdump log: %s" % output)
        assert_equal(bool(re.findall(r'IP.*%s' % self.tgs[0]['datapath_ip'], output)),allow)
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

    def abortTraffic(self):
        """
        Abort all traffic
        """
        self.step.genStep("Abort traffic.")
        list(map(lambda x: x.execute("killall -9 ping iperf"), [self.src_sess, self.dst_sess,self.wanemsession]))
        self.spa_session.execute("active-flows reset-all")
        time.sleep(3)
