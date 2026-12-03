import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_create_tunnel_group_only_two_labels
]
class TestTunnelGroupOnlyTwoLabels(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45943: Create tunnel group with only connect two labels and verify pathchar stats
    author:zdai
    """

    def init(self):
        self.overlay_name = "test111"
        self.beyond8196 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0361')))

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        if not self.gms_beyond904 and not self.vxoa_beyond9030:
            self.configTunnelGroup()
            self.applyTunnelGroup()
        self.tunnel_names = []
        self.createTunnels()
        self.step.genInfo("tunnel name:%s" % self.tunnel_names)
        self.verifyTunnelsUpCount(self.spsessions, max_tun=2)
        if self.beyond8196:
            self.step.genStep('1.Verify pathchar on appliance TX state is Active')
            self.sendIperfTraffic()
            time.sleep(5)
            self.verifyPathcharState(self.spsessions[0], pathState="Active")
            self.step.genStep('2.Verify pathchar after 3min, TX state is Short Idle')
            time.sleep(200)
            self.verifyPathcharState(self.spsessions[0], pathState='Short Idle')
            self.step.genStep('4.Verify pathchar after 5min TX state is Long Idle,RX state is Idle')
            time.sleep(310)
            self.verifyPathcharState(self.spsessions[0], pathState='Long Idle')
            self.step.genStep('5.Verify pathchar send traffic again, TX state is Active')
            self.sendIperfTraffic()
            time.sleep(10)
            self.verifyPathcharState(self.spsessions[0], pathState="Active")
        else:
            self.step.genStep('1.Verify pathchar on appliance TX state is Send,RX state is receive')
            self.sendIperfTraffic()
            time.sleep(5)
            self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")
            self.step.genStep('2.Verify pathchar after 3min, TX state is Short Idle,RX state is Idle')
            time.sleep(200)
            self.verifyPathchar(self.spsessions[0], txstate='Short Idle', rxstate="Idle")
            self.step.genStep('4.Verify pathchar after 5min TX state is Long Idle,RX state is Idle')
            time.sleep(310)
            self.verifyPathchar(self.spsessions[0], txstate='Long Idle', rxstate="Idle")
            self.step.genStep('5.Verify pathchar send traffic again, TX state is Send,RX state is Receive')
            self.sendIperfTraffic()
            time.sleep(10)
            self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")

    def test_path_char_create_tunnel_group_only_two_labels(self):
        self.systemVxoaPathCharTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.delTunnelGroup()
            if not self.gms_beyond904 and not self.vxoa_beyond9030:
                deleteTunnel(self.spsessions)
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def configTunnelGroup(self):
        tunnel_config = {
            "name": "test123",
            "topology": {
                "topologyType": 1,
                "hubs": [
                    ""
                ]
            },
            "crossConnect": False,
            "useAllAvailableInterfaces": False,
            "wanPorts": [
                "1",
                "2"
            ],
        }
        res = postGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS, tunnel_config)
        self.step.genInfo(res)

    def createTunnels(self):
        # Create maximum tunnels on both ends
        # e.g. interface tunnel SEL4-VX1000B_<redacted-ip>_to_<redacted-ip> create <redacted-ip> <redacted-ip>
        # e.g. interface tunnel SEL4-VX1000B_<redacted-ip>_to_<redacted-ip> admin up

        self.step.genStep("Use CLI to create max tunnels using the interfaces.")
        spa_wan0 = self.tb_para['SP1_APPIP']
        spd_wan0 = self.tb_para['SP2_APPIP']
        spa_wan1 = self.tb_para['SP3_APPIP']
        spd_wan1 = self.tb_para['SP4_APPIP']
        for i, sess in enumerate(self.spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            local_ip = spa_wan0 if i == 0 else spd_wan0
            remote_ip = spd_wan0 if i == 0 else spa_wan0
            name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
            sess.execute("interface tunnel %s create %s %s" % (name, local_ip, remote_ip))
            sess.execute("interface tunnel %s admin up" % name)
            self.tunnel_names.append(name)
            """
            remote_ip = spd_wan1 if i == 0 else spa_wan1
            name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
            sess.execute("interface tunnel %s create %s %s" % (name, local_ip, remote_ip))
            sess.execute("interface tunnel %s admin up" % name)
            self.tunnel_names.append(name)
            """
            local_ip = spa_wan1 if i == 0 else spd_wan1
            remote_ip = spd_wan1 if i == 0 else spa_wan1
            name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
            sess.execute("interface tunnel %s create %s %s" % (name, local_ip, remote_ip))
            sess.execute("interface tunnel %s admin up" % name)
            self.tunnel_names.append(name)
            """
            remote_ip = spd_wan0 if i == 0 else spa_wan0
            name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
            sess.execute("interface tunnel %s create %s %s" % (name, local_ip, remote_ip))
            sess.execute("interface tunnel %s admin up" % name)
            self.tunnel_names.append(name)
            """

    def delTunnelGroup(self):
        tunnelGroup = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS)
        for intf in tunnelGroup:
            if intf['name'] == 'test123':
                groupsId = intf['id']
                self.step.genInfo("groupsId:%s" % groupsId)
                deleteGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_ID % groupsId)
                break

    def verifyPathchar(self, spsession, txstate="Send", rxstate="Receive"):
        """
        :param
        :param
        :return:
        """
        self.step.genStep("Verify pathchar on tunnel %s" % self.tunnel_names[0])
        spsession.execute("no cli session paging enable")
        tmp = spsession.execute("show int tunnel %s pathchar" % self.tunnel_names[0])

        if ("8.1.7" in self.getCurrentVersion(spsession)):
            if (txstate == "Send"):
                txstate = "Default"
            state = re.findall(r'Path state:(.*[\w\d])', tmp)[0]
            assert_equal(state, "Default")
        else:
            aTXstateCur = re.findall(r'Path TX state:(.*[\w\d])', tmp)[0]
            assert_equal(aTXstateCur, txstate)
            TXfailedCur = re.findall(r'TX failed state:(.*[\w\d])', tmp)[0]
            RXfailedCur = re.findall(r'RX failed state:(.{1})', tmp)[0]
            assert_equal(TXfailedCur, '0')
            assert_equal(RXfailedCur, '0')

    def verifyPathcharState(self, spsession, veriType=None, pathState="Active"):
        """
        :param
        :param
        :return:
        """
        self.step.genStep("Verify pathchar on tunnel %s" % self.tunnel_names[0])
        spsession.execute("no cli session paging enable")
        tmp = spsession.execute("show tunnel %s pathchar-state" % self.tunnel_names[0])

        if ("8.1.7" in self.getCurrentVersion(spsession)):
            if (pathState == "Send"):
                pathState = "Default"
            state = re.findall(r'Path state:(.*[\w\d])', tmp)[0]
            assert_equal(state, "Default")
        else:
            actual_state = re.findall(r'Pathchar state:(.*[\w\d])', tmp)[0]
            self.step.genStep('Path TX state: expected: %s, actual: %s' % (pathState, actual_state))
            assert_true(actual_state in pathState)
            TXfailedCur = re.findall(r'TX failed state:(.*[\w\d])', tmp)[0]
            RXfailedCur = re.findall(r'RX failed state:(.{1})', tmp)[0]
            assert_equal(TXfailedCur, '0')
            assert_equal(RXfailedCur, '0')
