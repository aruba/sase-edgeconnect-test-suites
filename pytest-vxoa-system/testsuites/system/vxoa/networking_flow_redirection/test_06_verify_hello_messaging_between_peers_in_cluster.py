import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_flow_redirection_overlay,
    pytest.mark.test_hello_messaging_between_peers_in_cluster,
    pytest.mark.itest
]
class TestHelloMessagingBetweenPeersInCluster(SystemVxoaOverlayFlowRedirectionTemp, TestCase):
    """
    VXOA-60485: test_hello_messaging_between_peers_in_cluster
    author: <redacted>
    """

    def init(self):
        # Flow
        self.src_tg = 0
        self.dst_tg = 2
        # Flow Redirection Ownership and Cluster
        self.fr_ownership = 3
        self.fr_cluster = 2
        # Overlay boost
        self.overlay_boost_traffic = True
        # Verify traffic is optimized with TCP acceleration
        self.verify_tcp_acceleration = False
        # Set flow-redirection wait-time 500
        self.fr_waittime = 500
        self.dummy_peer = (lab_credentials.get('ip_1368'))

    def test_hello_messaging_between_peers_in_cluster(self):
        self.configPeerPriority(self.sps[0], peer_sp=self.sp_names[3], prio=100)
        self.configFlowRedirection()
        self.step.genStep("Verify hello messages between peers in cluster")
        sess=self.spsessions[0]
        peer_sess = self.spsessions[1]
        output = sess.execute("show cluster")
        rows = output.split("\r\n")
        for num, line in enumerate(rows):
            first_char = line.strip()[:1]
            if first_char.isdigit():
                self.step.genInfo("Found cluster peer: %s" % line)
                self.cluster_peer = line.strip().split()[0]
                self.step.genInfo("============================================")
                self.step.genInfo("Remove cluster peer: %s" % self.cluster_peer)
                self.step.genInfo("============================================")
                sess.execute('no cluster peer %s' % self.cluster_peer)
        sess.execute("clear cluster spcp")
        peer_sess.execute("clear cluster spcp")

        self.step.genInfo("Check no cluster is present")
        output = sess.execute("show cluster")
        assert_true('There isn\'t any cluster peer IP defined', output)

        self.step.genInfo("Check cluster is unreachable on peer side")
        time.sleep(30)
        output = peer_sess.execute("show cluster")
        status_reg_ex =re.search('.*\s+(\d{1,3}.\d{1,3}.\d{1,3}.\d{1,3})\s+([a-zA-Z]+)', output)
        assert_true(status_reg_ex.group(1) == self.sp1_mgmt1 and status_reg_ex.group(2) == 'Unreachable')
        time.sleep(10)
        self.step.genInfo("Verify that there is no hello packets between the peers")
        output = peer_sess.execute("show cluster spcp")
        hello_tx_pkt = re.search('.*\s+(\d{1,3}.\d{1,3}.\d{1,3}.\d{1,3})\s+Tx Hello\s+(\d+)',output)
        hello_rx_pkt = re.search('.*\s+Rx Hello\s+(\d+)',output)
        assert_true(hello_tx_pkt.group(1)==self.sp1_mgmt1 and hello_tx_pkt.group(2) == '0')
        assert_true(hello_rx_pkt.group(1) == '0')

        self.step.genInfo("============================================")
        self.step.genInfo("Re-add Peer cluster: %s" % self.cluster_peer)
        self.step.genInfo("============================================")
        sess.execute('cluster peer %s' % self.cluster_peer)
        time.sleep(20)
        output = sess.execute("show cluster")
        status_reg_ex = re.search('.*\s+(\d{1,3}.\d{1,3}.\d{1,3}.\d{1,3})\s+([a-zA-Z]+)', output)
        assert_true(status_reg_ex.group(1) == self.sp2_mgmt1 and status_reg_ex.group(2) == 'OK')
        time.sleep(20)
        self.step.genInfo("Verify that there is hello packets between the peers")
        output = peer_sess.execute("show cluster spcp")
        hello_tx_pkt = re.search('.*\s+(\d{1,3}.\d{1,3}.\d{1,3}.\d{1,3})\s+Tx Hello\s+(\d+)', output)
        hello_rx_pkt = re.search('.*\s+Rx Hello\s+(\d+)',output)
        assert_true(hello_tx_pkt.group(1) == self.sp1_mgmt1 and hello_tx_pkt.group(2) != '0')
        assert_true(hello_rx_pkt.group(1) != '0')
        time.sleep(20)
        output = sess.execute("show cluster spcp")
        hello_tx_pkt = re.search('.*\s+(\d{1,3}.\d{1,3}.\d{1,3}.\d{1,3})\s+Tx Hello\s+(\d+)', output)
        hello_rx_pkt = re.search('.*\s+Rx Hello\s+(\d+)',output)
        assert_true(hello_tx_pkt.group(1) == self.sp2_mgmt1 and hello_tx_pkt.group(2) != '0')
        assert_true(hello_rx_pkt.group(1) != '0')

        self.step.genInfo("===========================================================")
        self.step.genInfo("Remove cluster peer: %s and Add a dummy peer" % self.cluster_peer)
        self.step.genInfo("===========================================================")
        sess.execute('no cluster peer %s' % self.cluster_peer)
        sess.execute('cluster peer %s' % self.dummy_peer)
        output = sess.execute("show cluster")
        status_reg_ex = re.search('.*\s+(\d{1,3}.\d{1,3}.\d{1,3}.\d{1,3})\s+([a-zA-Z]+)', output)
        assert_true(status_reg_ex.group(1) == self.dummy_peer and (status_reg_ex.group(2) == 'Unknown' or status_reg_ex.group(2) == 'Unreachable'))
        self.step.genInfo("Remove Dummy cluster peer")
        sess.execute('no cluster peer %s' % self.dummy_peer)
        sess.execute('cluster peer %s' % self.cluster_peer )

        for i in range(0,5):
            output = sess.execute("show cluster")
            status_reg_ex = re.search('.*\s+(\d{1,3}.\d{1,3}.\d{1,3}.\d{1,3})\s+([a-zA-Z]+)', output)
            if (status_reg_ex.group(1) == self.sp2_mgmt1 and status_reg_ex.group(2) == 'OK'):
                self.step.genInfo("Clusters are UP")
                break
            elif i < 4:
                time.sleep(5)
            else:
                self.step.genInfo("Clusters are not UP")

        self.step.genInfo("===========================================================")
        self.step.genInfo("Shutdown cluster interface and verify the behaviour")
        self.step.genInfo("===========================================================")
        sess.execute('interface %s shutdown' % self.cluster_if)
        for i in range(0,5):
            output = sess.execute("show cluster")
            status_reg_ex = re.search('.*\s+(\d{1,3}.\d{1,3}.\d{1,3}.\d{1,3})\s+([a-zA-Z]+)', output)
            if (status_reg_ex.group(1) == self.sp2_mgmt1 and status_reg_ex.group(2) == 'Unreachable'):
                self.step.genInfo("Clusters are UP")
                break
            elif i < 4:
                time.sleep(5)
            else:
                self.step.genInfo("Clusters are not UP")

        self.step.genInfo("Bring up cluster interface and verify the behaviour")
        sess.execute('no interface %s shutdown' % self.cluster_if)

        for i in range(0,5):
            output = sess.execute("show cluster")
            status_reg_ex = re.search('.*\s+(\d{1,3}.\d{1,3}.\d{1,3}.\d{1,3})\s+([a-zA-Z]+)', output)
            if (status_reg_ex.group(1) == self.sp2_mgmt1 and status_reg_ex.group(2) == 'OK'):
                self.step.genInfo("Clusters are UP")
                break
            elif i < 4:
                time.sleep(5)
            else:
                self.step.genInfo("Clusters are not UP")
        sess.execute('write memory')

        self.step.genInfo("===========================================================")
        self.step.genInfo("Reboot appliance and verify alarm is raised appropriately")
        self.step.genInfo("===========================================================")

        self.step.genStep("Reboot Appliance")
        sess.execute('reboot')
        time.sleep(60)
        json_data = applianceGet(RestURL.ALARM,self.sps[1])
        self.step.genInfo(str(json_data))
        if "Flow redirection cluster peer is down" in (str(json_data)):
            self.step.genInfo("Alarm raised as expected ")
        else:
            self.step.genInfo("Alarm is not raised")

        '''
        time.sleep(60)
        output = peer_sess.execute("show cluster")
        status_reg_ex = re.search('.*\s+(\d{1,3}.\d{1,3}.\d{1,3}.\d{1,3})\s+([a-zA-Z]+)', output)
        assert_true(status_reg_ex.group(1) == self.sp1_mgmt1 and status_reg_ex.group(2) == 'OK')
        '''

        session.waitForAppliancesToReboot([sess])
        self.step.genStep("Wait 50 seconds to reboot spa")
        time.sleep(90)
        self.step.genStep("Regain appliance session")
        sess.close()
        sess = ApplianceSession(self.sps[0])
        time.sleep(60)
        output = sess.execute("enable")
        output = sess.execute("show cluster")
        status_reg_ex = re.search('.*\s+(\d{1,3}.\d{1,3}.\d{1,3}.\d{1,3})\s+([a-zA-Z]+)', output)
        assert_true(status_reg_ex.group(1) == self.sp2_mgmt1 and status_reg_ex.group(2) == 'OK')

        json_data = applianceGet(RestURL.ALARM, self.sps[1])
        self.step.genInfo(str(json_data))
        if not "Flow redirection cluster peer is down" in (str(json_data)):
            self.step.genInfo("Alarm cleared ")
        else:
            self.step.genInfo("Alarm is not cleared")
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def configPeerPriority(self,sp,peer_sp,prio=100,config=True):
        self.step.genInfo("Configure peer priority to create asymmetry")
        response = applianceGetBySp(RestURL.PEER_PRIORITY, sp)
        if config:
            prio_json = {
                peer_sp : int(prio)
            }
        else:
            prio_json = {}
        response= appliancePostBySp(RestURL.PEER_PRIORITY,prio_json, sp)
        self.step.genInfo(response)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings')
            self.abortTraffic(0)
            deleteTunnel(self.spsessions)
            self.configPeerPriority(self.sps[0], peer_sp=self.sp_names[3], config=False)
            self.configRoutePolicies('disable')
            self.configQosPolicies('disable')
            self.configOptPolicies('disable')

            if self.overlay_enable:
                self.step.genStep('Remove applied overlay.')
                self.gmsrest.removeApplyOverlay()
                self.gmsrest.delOverlays()
                self.step.genStep('Sleep 15 seconds.')
                time.sleep(15)
                self.step.genStep('Remove ACL')
                self.configACL('disable')
            else:
                self.step.genStep('Remove tunnels')
                deleteTunnel(self.spsessions)

            self.step.genStep('Close TGs.')
            clearAllTgInfos(self.tgs)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
















