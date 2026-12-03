import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_bonded_tunnel_817_818,
    pytest.mark.skip()
]
class TestBondedTunnel817to818(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45913: Create a bonded tunnel with one appliance running 8.1.7 and other running 8.1.8, verify pathchar-state
    author:zdai
    """

    def init(self):
        self.spa_test_version = (lab_credentials.get('ip_0347'))
        self.spb_test_version = (lab_credentials.get('ip_0353') + '_71799')
        self.bonding_policy = 1
        self.overlay_name = "overlay_818_817"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        if (self.spa_test_version in self.getCurrentVersion(self.spsessions[0])):
            pass
        else:
            self.step.genStep("Upgrade SPA version to %s" % self.spa_test_version)
            self.upgradeSP(self.spsessions[0], self.spa_test_version)
            self.__rebootSP(self.spsessions[0])

        if (self.spb_test_version in self.getCurrentVersion(self.spsessions[1])):
            pass
        else:
            self.step.genStep("Upgrade SPB version to %s" % self.spb_test_version)
            self.upgradeSP(self.spsessions[1], self.spb_test_version)
            self.__rebootSP(self.spsessions[1])

        time.sleep(60)
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.step.genStep("Upgrade finished,begin to configure...")
        self.connectGms()
        self.gmsrest.renameInterfaceLabels()
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.configOverlay()

        self.step.genStep('1.on applianceA Path state is Default, on applianceB TX state is Send,RX state is receive')
        self.sendIperfTraffic()
        time.sleep(5)
        self.verifyPathchar(spsession=self.spsessions[0], txstate="Send")
        self.verifyPathchar(spsession=self.spsessions[1], txstate="Send")
        self.step.genStep('2.After 1min,applianceA Path state is Short Idle, applianceB TX state is Short Idle,RX state is Idle')
        self.__abortSendTrafficsByIperf()
        time.sleep(65)
        self.verifyPathchar(spsession=self.spsessions[0], txstate="Short Idle")
        self.verifyPathchar(spsession=self.spsessions[1], txstate='Short Idle')
        self.step.genStep('3.Verify pathchar send traffic again, TX state is Default,RX state is Receive')
        self.sendIperfTraffic()
        time.sleep(5)
        self.verifyPathchar(spsession=self.spsessions[0], txstate="Send")
        self.verifyPathchar(spsession=self.spsessions[1], txstate="Send")
        self.step.genStep('4.Verify pathchar after 6min TX state is Long Idle,RX state is Idle')
        self.__abortSendTrafficsByIperf()
        time.sleep(370)
        self.verifyPathchar(spsession=self.spsessions[0], txstate='Long Idle')
        self.verifyPathchar(spsession=self.spsessions[1], txstate='Long Idle')
        self.step.genStep('5.Verify pathchar send traffic again, TX state is Default,RX state is Receive')
        self.sendIperfTraffic()
        time.sleep(5)
        self.verifyPathchar(spsession=self.spsessions[0], txstate="Send")
        self.verifyPathchar(spsession=self.spsessions[1], txstate="Send")

    def test_path_char_create_bonded_tunnel_one817_one818(self):
        self.systemVxoaPathCharTemp()

    def verifyPathchar(self,spsession, veriType=None, txstate="Send"):
        """
        Verify pathchar.
        :param veriType:fastfail or None(path-char)
        :param txstate:spa's path-char TXstateCur
        :param pathstate:If version was 8.1.7, it can't verify pathchar, pathsate is Default
        :return:
        """
        if (spsession == self.spsessions[1]):
            tunnelName = self.getTunnelByOverlay(spsession, self.tunnel_overlay2)
            self.bestLink = self.getBestLink(spsession, self.tunnel_overlay2)
        else:
            tunnelName = self.getTunnelByOverlay(spsession, self.tunnel_overlay)
            self.bestLink = self.getBestLink(spsession, self.tunnel_overlay)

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
            #self.step.genInfo("Verify on spa")
        appliance_list = spaTunnelName if spsession == self.spsessions[0] else spbTunnelName
        #applianceb_list = spbTunnelName if spsession == self.spsessions[0] else spaTunnelName

        for i, tunnelname in enumerate(appliance_list):
            spsession.execute("no cli session paging enable")
            self.step.genStep("Verify pathchar on tunnel %s" % tunnelname)
            spsession.execute("no cli session paging enable")
            tmp = spsession.execute("show int tunnel %s pathchar" % tunnelname)
            if ("8.1.7" in self.getCurrentVersion(spsession)):
                if(txstate=="Send"):
                    txstate = "Default"

                if(i==0):
                    a = ' '.join(tmp.split())
                    state = re.findall(r'Path state:(.*) Feedback counters', a)[0]
                    assert_equal(state, txstate)
                else:
                    a = ' '.join(tmp.split())
                    state = re.findall(r'Path state:(.*) Feedback counters', a)[0]
                    assert_equal(state, "Default")
            else:
                aTXstateCur = re.findall(r'Path TX state:(.*[\w\d])', tmp)[0]
                #aRXstateCur = re.findall(r'Path RX state:(.*[\w\d])', tmp)[0]
                assert_equal(aTXstateCur, txstate)
                TXfailedCur = re.findall(r'TX failed state:(.*[\w\d])', tmp)[0]
                RXfailedCur = re.findall(r'RX failed state:(.{1})', tmp)[0]
                assert_equal(TXfailedCur, '0')
                assert_equal(RXfailedCur, '0')

    def sendIperfTraffic(self):
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf3 -s -p 2481 &')
        self.tga['tgsess'].execute('nohup iperf3 -c  %s -t 100 -b 4.000000M -u -l 8K -p 2481 &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])

    def __abortSendTrafficsByIperf(self):
        self.tga['tgsess'].execute("killall iperf3")
        self.tgb['tgsess'].execute("killall iperf3")

    def __rebootSP(self, spsession):
        spsession.execute('config t')
        spsession.execute('write mem')
        time.sleep(2)
        spsession.execute('reboot')
        self.step.genInfo(" Waiting rebooting .... ")
        time.sleep(120)
        spsession.close()

        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.upgradeSP(self.spsessions[0], self.spa_current_version)
            self.upgradeSP(self.spsessions[1], self.spb_current_version)
            if (self.spa_current_version in self.getCurrentVersion(self.spsessions[0])):
                pass
            else:
                self.step.genStep("Restore again, SPA version to %s" % self.spa_current_version)
                self.upgradeSP(self.spsessions[0], self.spa_current_version)

            if (self.spb_current_version in self.getCurrentVersion(self.spsessions[1])):
                pass
            else:
                self.step.genStep("Restore again, SPB version to %s" % self.spb_current_version)
                self.upgradeSP(self.spsessions[1], self.spb_current_version)
            self.configLabelsOnSP()
            self.step.genStep('Configure Interface labels on appliances B')
            tmp = [('system router rtr1 ip ' + lab_credentials.get('ip_1332') + ' label 5'), ('system router rtr2 ip ' + lab_credentials.get('ip_1339') + ' label 5'),
                   ('system router rtr3 ip ' + lab_credentials.get('ip_1330') + ' label 1'), ('system router rtr4 ip ' + lab_credentials.get('ip_1337') + ' label 2')]
            for info in tmp:
                response_tmp = self.spsessions[1].execute(info)
                self.step.genInfo("Get response:%s" % response_tmp)
                loop_time = 0
                while 'not a valid label' in response_tmp:
                    time.sleep(20)
                    loop_time = loop_time + 1
                    response_tmp = self.spsessions[1].execute(info)
                    self.step.genInfo("loop_time:%s" % loop_time)
                    if loop_time == 20:
                        self.step.genInfo("Config '%s' on SPB failed." % info)
                        assert_false('not a valid label' in response_tmp)
            rmWanemDelay(self.wanemsessions[0])
            rmWanemDelay(self.wanemsessions[1])
            closeWanemCliSession(self.wanemsessions[0])
            closeWanemCliSession(self.wanemsessions[1])
            self.__abortSendTrafficsByIperf()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)