import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_qos_common,
    pytest.mark.test_path_char_create_tunnel_with_dscp_mark_tcp
]
class TestPathcharDscpMarkSendTCP(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-47289:Create an underlay tunnel; check the dscp value for tunnel send the traffic with same dscp marking and verify QoS stats and measure loss stats
    author:zdai
    """

    def init(self):
        self.overlay_name = "test111"
        self.bonding_policy = 1
        self.delay_jitter_loss = "0 0 10"

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        deleteTunnel(self.spsessions)
        self.startOverlayManager(dscp="af33",overlayManer=False) #Turn off overlay manerger

        tunnelGroup={
            "name": "test123",
            "topology": {
                "topologyType": 1,
                "hubs": [],
                "useRegions": False
            },
            "wanPorts": [
            "1",
            "2"
            ],
            "useAllAvailableInterfaces": False,
            "crossConnect": False,
            "multiCrossConnect": {},
            "useRegions": False
        }
        postGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS, tunnelGroup)
        tunnelGroup = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS)
        for intf in tunnelGroup:
            if intf['name'] == 'test123':
                self.groupsId = intf['id']
                self.step.genInfo("groupsId:%s" % self.groupsId)

        configGroup={
            self.groupsId: [
                "0.NE",
                "1.NE"
            ]
        }
        postGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_ASSOCIATION, configGroup)
        #self.step.genInfo("=================== Wait 60s ====================")
        #time.sleep(60)
        self.verifyTunnelsUpCount(self.spsessions, max_tun=2)
        self.tunnel_names = self.getTunnelList([self.spsessions[0]])
        self.step.genInfo("spa tunnel list:%s" % self.tunnel_names)

        self.configureDelayJitterLossOnWanem()
        self.step.genStep('0.Verify pathchar after 5min TX state is Long Idle,RX state is Idle')
        self.__abortSendTrafficsByIperf()
        time.sleep(310)
        self.circ_tag = 0
        self.verifyPathchar(self.spsessions[0], txstate='Long Idle', rxstate="Idle")

        self.step.genStep('1.Verify pathchar on appliance TX state is Send,RX state is receive')
        self.sendIperfTraffic()
        for exp in self.tunnel_names:
            self.step.genInfo("Current tunnel:%s"%exp)
            response=self.spsessions[0].execute("show tunnel %s" % exp)
            if "_MPLS-MPLS" in response:
                exptunnel = exp
        tunnelID = self.getTunnelID(exptunnel)
        #self.verifyDelayJitterLossIntroduced(self.spsessions[0], tunnelID)   --VXOA-46156
        time.sleep(5)
        self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")


    def test_path_char_create_tunnel_with_dscp_mark_send_tcp(self):
        self.systemVxoaPathCharTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.delTunnelGroup()
            deleteTunnel(self.spsessions)
            self.cancelBuildtunnel()
            self.__abortSendTrafficsByIperf()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def __abortSendTrafficsByIperf(self):
        self.tga['tgsess'].execute("killall iperf3")
        self.tga['tgsess'].execute("killall iperf")
        self.tga['tgsess'].execute("killall ping")
        self.tgb['tgsess'].execute("killall iperf3")
        self.tgb['tgsess'].execute("killall iperf")
        self.tgb['tgsess'].execute("killall ping")

    def delTunnelGroup(self):
        tunnelGroup = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS)
        for intf in tunnelGroup:
            if intf['name'] == 'test123':
                groupsId = intf['id']
                self.step.genInfo("groupsId:%s" % groupsId)
                deleteGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_ID % groupsId)
                break

    """
    def createTunnels(self):
        # Create maximum tunnels on both ends
        # e.g. interface tunnel SEL4-VX1000B_<redacted-ip>_to_<redacted-ip> create <redacted-ip> <redacted-ip>
        # e.g. interface tunnel SEL4-VX1000B_<redacted-ip>_to_<redacted-ip> admin up

        self.step.genStep("Use CLI to create max tunnels using the interfaces.")
        spa_wan0 = self.tb_para['SP1_APPIP']
        spd_wan0 = self.tb_para['SP2_APPIP']

        for i, sess in enumerate(self.spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            local_ip = spa_wan0 if i == 0 else spd_wan0
            remote_ip = spd_wan0 if i == 0 else spa_wan0
            name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
            sess.execute("interface tunnel %s create %s %s" % (name, local_ip, remote_ip))
            sess.execute("interface tunnel %s admin up" % name)
            self.tunnel_names.append(name)
    """

    def sendIperfTraffic(self):
        # af33:0x78
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf -s -p 2481 &')
        self.tga['tgsess'].execute(
            'nohup iperf -c %s -i 1 -t 180000000 -b 10M -r -S 0x78 -p 2481 &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])

    def verifyPathchar(self, spsession, txstate="Send", rxstate="Receive"):
        """
        :param
        :param
        :return:
        """
        self.step.genStep("Verify pathchar on tunnel %s" % self.tunnel_names[0])
        spsession.execute("no cli session paging enable")

        tmp = self.spsessions[0].execute("show int tunnel %s stats qos af33" % self.tunnel_names[0])
        c = ' '.join(tmp.split())
        if (self.circ_tag == 0):
            self.ori_txbyte = re.findall(r'TX bytes: (.*) TX packets: ', c)[0]
            self.ori_txpacket = re.findall(r'TX packets: (.*) RX error correcting packets: ', c)[0]
            self.circ_tag = self.circ_tag + 1
        elif (self.circ_tag == 1):
            self.step.genInfo("Verify overlay's TX bytes and TX packets increase")
            self.curr_txbyte = re.findall(r'TX bytes: (.*) TX packets: ', c)[0]
            self.curr_txpacket = re.findall(r'TX packets: (.*) RX error correcting packets: ', c)[0]
            assert_true(int(self.ori_txbyte) < int(self.curr_txbyte))
            assert_true(int(self.ori_txpacket) < int(self.curr_txpacket))
        else:
            self.circ_tag = self.circ_tag + 1