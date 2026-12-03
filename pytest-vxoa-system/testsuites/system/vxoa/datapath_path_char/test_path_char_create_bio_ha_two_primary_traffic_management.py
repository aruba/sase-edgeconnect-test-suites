import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_bio_ha_two_primary_traffic_management
]
class TestBioHATwoPrimaryTrafficManagement(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-47287:Command for verifying pathchar for each qos using command "show int tunnel <tunnel_name> pathchar-state
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "bio_config"
        self.ratio_low = 4
        self.ratio_high = 20
        self.beyond8196 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0361')))

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec.")
        self.startOverlayManager(mode="ipsec")
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]],
                                         self.wan_labels[self.drive_data['wan_labels'][1]]],
                             "backup": [],
                             "multiCrossConnect": self.multiCrossConnect
                             },
                "boostTraffic": True,
                "lanDscp": "trust-lan",
                "wanDscp": "af33",
                "trafficClass": "3"
                }
        self.configOverlay(data)
        self.circ_tag = 0

        time.sleep(50)
        self.verifyProcess()


    def test_bio_ha_two_primary_traffic_management(self):
        self.systemVxoaPathCharTemp()

    def sendIperfTraffic(self):
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf3 -s -p 2481 &')
        self.tga['tgsess'].execute('nohup iperf3 -c  %s -t 100 -b 4.000000M -l 8K -p 2481 &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])

    def verifyProcess(self):
        if self.beyond8196:
            self.step.genStep('1.Verify pathchar on appliance TX state is Active')
            self.sendIperfTraffic()
            time.sleep(10)
            self.verifyPathcharState(pathState="Active")
            self.step.genStep('2.Verify pathchar after 3min, TX state is Short Idle,RX state is Idle')
            time.sleep(200)
            self.verifyPathcharState(pathState='Short Idle')
            self.step.genStep('3.Verify pathchar send traffic again, TX state is Active,RX state is Receive')
            self.sendIperfTraffic()
            time.sleep(10)
            self.verifyPathcharState(pathState="Active")
        else:
            self.step.genStep('1.Verify pathchar on appliance TX state is Send,RX state is receive')
            self.sendIperfTraffic()
            time.sleep(10)
            self.verifyPathchar(txstate="Send")
            self.step.genStep('2.Verify pathchar after 1min, TX state is Short Idle,RX state is Idle')
            time.sleep(65)
            self.verifyPathchar(txstate='Short Idle')
            self.step.genStep('3.Verify pathchar send traffic again, TX state is Send,RX state is Receive')
            self.sendIperfTraffic()
            time.sleep(10)
            self.verifyPathchar(txstate="Send")

    def verifyPathchar(self, txstate):
        """
        :param txstate:spa's path-char TXstateCur
        :param
        :return:
        """
        if (self.overlayType == 'Cross'):
            spbTunnelList = [self.tunnel_overlay2, self.tunnel_mpls2, self.tunnel_internet2, self.tunnel_mpls_inter2,
                         self.tunnel_inter_mpls2]
            spaTunnelList = [self.tunnel_overlay, self.tunnel_mpls, self.tunnel_internet, self.tunnel_inter_mpls,
                         self.tunnel_mpls_inter]
        elif (self.overlayType == None):
            spbTunnelList = [self.tunnel_overlay2, self.tunnel_mpls2, self.tunnel_internet2]
            spaTunnelList = [self.tunnel_overlay, self.tunnel_mpls, self.tunnel_internet]

        spaTunnelName = []
        spbTunnelName = []
        for i,info in enumerate(spaTunnelList):
            tunnelName = self.getTunnelByOverlay(self.spsessions[0], info)
            spaTunnelName.append(tunnelName)
        for i,info in enumerate(spbTunnelList):
            tunnelName = self.getTunnelByOverlay(self.spsessions[1], info)
            spbTunnelName.append(tunnelName)
            self.step.genInfo("Verify on spa")
        #applianceName=spaTunnelName if spsession == self.spsessions[0] else spbTunnelName

        for i,tunnelname in enumerate(spaTunnelName):
            self.step.genStep("Verify pathchar on tunnel %s" % tunnelname)
            self.spsessions[0].execute("no cli session paging enable")
            tmp = self.spsessions[0].execute("show int tunnel %s pathchar" % tunnelname)
            a = ' '.join(tmp.split())
            if (i==0):
                self.step.genInfo("Verify overlay's Last packet")
                last_dscp=re.findall(r'Last packet DSCP:(.*) Last packet Traffic', a)[0]
                assert_equal(last_dscp, "120")
                lst_traff_class = re.findall(r'Last packet Traffic Class :(\d*)', a)[0]
                assert_equal(lst_traff_class, "3")
                tmp = self.spsessions[0].execute("show int tunnel %s stats qos af33" % tunnelname)
                c = ' '.join(tmp.split())
                if(self.circ_tag==0):
                    self.ori_txbyte = re.findall(r'TX bytes: (\d*)', c)[0]
                    self.ori_txpacket = re.findall(r'TX packets: (\d*)', c)[0]
                    self.circ_tag = self.circ_tag + 1
                elif (self.circ_tag == 2):
                    self.step.genInfo("Verify overlay's TX bytes and TX packets increase")
                    self.curr_txbyte = re.findall(r'TX bytes: (\d*)', c)[0]
                    self.curr_txpacket = re.findall(r'TX packets: (\d*)', c)[0]
                    assert_true(int(self.ori_txbyte) < int(self.curr_txbyte))
                    assert_true(int(self.ori_txpacket) < int(self.curr_txpacket))
                else:
                    self.circ_tag = self.circ_tag + 1

    def verifyPathcharState(self, pathState="Active"):
        """
        :param txstate:spa's path-char TXstateCur
        :param
        :return:
        """
        if (self.overlayType == 'Cross'):
            spbTunnelList = [self.tunnel_overlay2, self.tunnel_mpls2, self.tunnel_internet2, self.tunnel_mpls_inter2,
                         self.tunnel_inter_mpls2]
            spaTunnelList = [self.tunnel_overlay, self.tunnel_mpls, self.tunnel_internet, self.tunnel_inter_mpls,
                         self.tunnel_mpls_inter]
        elif (self.overlayType == None):
            spbTunnelList = [self.tunnel_overlay2, self.tunnel_mpls2, self.tunnel_internet2]
            spaTunnelList = [self.tunnel_overlay, self.tunnel_mpls, self.tunnel_internet]

        spaTunnelName = []
        spbTunnelName = []
        for i,info in enumerate(spaTunnelList):
            tunnelName = self.getTunnelByOverlay(self.spsessions[0], info)
            spaTunnelName.append(tunnelName)
        for i,info in enumerate(spbTunnelList):
            tunnelName = self.getTunnelByOverlay(self.spsessions[1], info)
            spbTunnelName.append(tunnelName)
            self.step.genInfo("Verify on spa")
        #applianceName=spaTunnelName if spsession == self.spsessions[0] else spbTunnelName

        for i,tunnelname in enumerate(spaTunnelName):
            self.step.genStep("Verify pathchar on tunnel %s" % tunnelname)
            self.spsessions[0].execute("no cli session paging enable")
            tmp = self.spsessions[0].execute("show tunnel %s pathchar-state" % tunnelname)
            # a = ' '.join(tmp.split())
            if (i==0):
                self.step.genInfo("Verify overlay's Last packet")
                last_dscp=re.findall(r'Last packet DSCP:(.*[\w\d])', tmp)[0]
                assert_equal(last_dscp, "120")
                lst_traff_class = re.findall(r'Last packet Traffic Class :(.*[\w\d])', tmp)[0]
                assert_equal(lst_traff_class, "3")
                actual_state = re.findall(r'Pathchar state:(.*[\w\d])', tmp)[0]
                self.step.genStep('Path TX state: expected: %s, actual: %s' % (pathState, actual_state))
                assert_true(actual_state in pathState)
                TXfailedCur = re.findall(r'TX failed state:(.*[\w\d])', tmp)[0]
                RXfailedCur = re.findall(r'RX failed state:(.{1})', tmp)[0]
                assert_equal(TXfailedCur, '0')
                assert_equal(RXfailedCur, '0')
                # this qos command is not supported so comment it
                # tmp = self.spsessions[0].execute("show int tunnel %s stats qos af33" % tunnelname)
                # c = ' '.join(tmp.split())
                # if(self.circ_tag==0):
                #     self.ori_txbyte = re.findall(r'TX bytes: (\d*)', c)[0]
                #     self.ori_txpacket = re.findall(r'TX packets: (\d*)', c)[0]
                #     self.circ_tag = self.circ_tag + 1
                # elif (self.circ_tag == 2):
                #     self.step.genInfo("Verify overlay's TX bytes and TX packets increase")
                #     self.curr_txbyte = re.findall(r'TX bytes: (\d*)', c)[0]
                #     self.curr_txpacket = re.findall(r'TX packets: (\d*)', c)[0]
                #     assert_true(int(self.ori_txbyte) < int(self.curr_txbyte))
                #     assert_true(int(self.ori_txpacket) < int(self.curr_txpacket))
                # else:
                #     self.circ_tag = self.circ_tag + 1