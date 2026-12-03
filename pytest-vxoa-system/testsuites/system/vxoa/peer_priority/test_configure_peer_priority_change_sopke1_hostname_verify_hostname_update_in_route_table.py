import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import random
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_peer_priority,
    pytest.mark.peer_priority,
    pytest.mark.TestConfigPeerPriorityChangeSpoke1HostnameVerifyHostnameUpdateInRouteTable
]
class TestConfigPeerPriorityChangeSpoke1HostnameVerifyHostnameUpdateInRouteTable(TestCase):
    """
    TE-412: New automation task for customer defect VXOA-46147
    author: shchen
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # appliances vxc is hub, vxa,vxb are spokes.
        self.sp_name = ['vxc', 'vxa', 'vxb']
        self.sps = [
            ApMgmGlobals.getApplianceByIndex('c'),
            ApMgmGlobals.getApplianceByIndex('a'),
            ApMgmGlobals.getApplianceByIndex('b')
        ]
        for i, sp in enumerate(self.sps):
            self.step.genInfo('%s: %s' % (self.sp_name[i], sp))
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # tgs
        self.tgs_name = ['tgc', 'tga', 'tgb']
        self.tgs = createSpecificTgInfos(self.tgs_name)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        # vxc wan0
        self.spc_wan0 = self.tb_para['SP3_APPIP']
        # vxa bvi0
        self.spa_bvi0 = self.tb_para['SP1_APPIP']
        # vxb wan0
        self.spb_wan0 = self.tb_para['SP2_APPIP']
        # tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['c2a', self.spc_wan0, self.spa_bvi0, 0],
            ['c2b', self.spc_wan0, self.spb_wan0, 0],
            ['a2c', self.spa_bvi0, self.spc_wan0, 1],
            ['b2c', self.spb_wan0, self.spc_wan0, 2],
        ]
        # verify tunnels
        self.exp_tn = [2, 1, 1]
        # peer priority
        self.peer_priority = [
            [self.sps[0]['name'], random.randint(1, 1023)],
            [self.sps[1]['name'], random.randint(1, 1023)],
            [self.sps[2]['name'], random.randint(1, 1023)]
        ]
        # add subnet
        self.subnet_1 = (lab_credentials.get('ip_3103') + "/24")

        self.user_subnets = [
            # [Subnet/Mask, Metric, Is Local, Advertise to Peers, Exclude, Comment, Appliance]
            [self.subnet_1, 50, 'enable', 'enable', 'disable', '', 1],
            [self.subnet_1, 50, 'enable', 'enable', 'disable', '', 2]
        ]
        self.vxoa_version = getApplianceVersion(self.spsessions[0], "first_3d_int")

    def __configSystemOptimization(self, status='disable'):
        for sp,sess in enumerate(self.spsessions):
            self.step.genStep("%s 'IP Id auto optimization' and 'TCP auto optimization' on %s" % (status,self.sp_name[sp]))
            sess.execute('system auto-ipid %s' % status)
            sess.execute('system auto-syn  %s' % status)

    def __configTunnels(self):
        # Create tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        for num,sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Verify tunnels are created and up/active
        for i,sess in enumerate(self.spsessions):
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (self.exp_tn[i], self.sp_name[i]))
            count = 0
            for j in range(10):
                response = sess.execute("show tunnel summary")
                count = response.count("Up - Active")
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == self.exp_tn[i]:
                    break
                time.sleep(10)
            assert_equal(count, self.exp_tn[i])

    def __configSubnetSharing(self, status='enable'):
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (status, self.sp_name[sp]))
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets' on %s" % (status, self.sp_name[sp]))
            configLocalSubnetsSharing(sess, status)

    def __deletePeerPriority(self, sp):
        self.step.genStep("Delete Peer Priority List on %s" % self.sp_name[sp])
        response = self.spsessions[sp].execute("show system peer-list")
        peer_cnt = int(re.findall(r'Endpoints count:\s*(\d+)', response, re.M)[0])
        self.step.genInfo("Endpoints count: %s" % peer_cnt)
        if peer_cnt >=1:
            self.step.genInfo("Found %s of peers." % peer_cnt)
            rows = response.split('\r\n')
            for row in rows:
                if row.strip().startswith('idx'):
                    peer_list = row.split()
                    peer_name = peer_list[1]
                    peer_priority = int(re.findall(r'prio:\s*(\d+)', row, re.M)[0])
                    if peer_name != self.peer_priority[sp][0] and peer_priority != 1024:
                        self.step.genStep("Delete Peer Priority List %s from %s" % (peer_name, self.sp_name[sp]))
                        self.spsessions[sp].execute("no system peer-list %s" % peer_name)
        else:
            self.step.genInfo("No tunnel/peer or tunnel down.")

    def __configPeerPriorityOnHub(self):
        self.step.genStep("Add Peer Priority 1 for Spoke 1 on %s" % self.sp_name[0])
        self.spsessions[0].execute("system peer-list %s %s" %(self.sps[1]['name'], 1))
        self.step.genStep("Wait for 5s")
        time.sleep(5)

    def addRouteOnBothSpoke(self):
        self.step.genStep(("Add route " + lab_credentials.get('ip_3103') + "/24 on both Spok1 and Spoke2"))
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("Add user subnet on %s" % self.sp_name[sp])
            for subnet in self.user_subnets:
                if subnet[-1] == sp:
                    # remove
                    sess.execute("no subnet %s" % subnet[0])
                    if 0 < self.vxoa_version <= 816:
                        # add new one
                        sess.execute("subnet %s metric %s" % (subnet[0], subnet[1]))
                        sess.execute("subnet %s local %s" % (subnet[0], subnet[2]))
                        sess.execute("subnet %s" % subnet[0])
                        sess.execute("subnet %s advertize %s" % (subnet[0], subnet[3]))
                        sess.execute("subnet %s exclude %s" % (subnet[0], subnet[4]))
                        sess.execute("subnet %s comment '%s'" % (subnet[0], subnet[5]))
                    else:
                        # Manually added routes that not advertised to peer are considered as local on 8.1.7+.
                        if subnet[2].strip() == 'disable':
                            sess.execute("no subnet %s" % subnet[0])
                        else:
                            sess.execute("subnet %s metric %s" % (subnet[0], subnet[1]))
                            sess.execute("subnet %s" % subnet[0])
                            sess.execute("subnet %s advertize %s" % (subnet[0], subnet[2]))
            sess.execute("write memory")
        """
        spa_cmd = ["subnet <redacted-ip>/24 interface default metric 50",
                   "subnet <redacted-ip>/24 interface default advertize enable"]
        map(lambda x: self.spsessions[1].execute(x), spa_cmd)
        map(lambda x: self.spsessions[2].execute(x), spa_cmd)
        self.step.genStep("Wait for 30s.")
        time.sleep(30)
        """

    def checkLearnRouteOnHub(self):
        self.step.genStep("Check learned route on Hub1, It learned route from both Spoke1 and Spoke2 without peer priority.")
        if 0 < self.vxoa_version <= 817:
            routes_data = applianceGetBySp(RestURL.SUBNETS_ALL, self.sps[0])
            routes_data_str = routes_data["subnets"]["entries"]
            for test_data in routes_data_str:
                if test_data["prefix"] == self.subnet_1 and test_data["peername"] == "ppa-vxa":
                    self.step.genStep("Subnets %s is learned from %s" % (test_data["prefix"], test_data["peername"]))
                if test_data["prefix"] == self.subnet_1 and test_data["peername"] == "ppa-vxb":
                    self.step.genStep("Subnets %s is learned from %s" % (test_data["prefix"], test_data["peername"]))

        else:
            routes_data = applianceGetBySp(RestURL.SUBNETS3_ALL, self.sps[0])
            routes_data_str = routes_data["subnets"]["entries"]
            for test_data in routes_data_str:
                if test_data["state"]["prefix"] == self.subnet_1 and test_data["state"]["peername"] == "ppa-vxa":
                    self.step.genStep("Subnets %s is learned from %s" % (test_data["state"]["prefix"], test_data["state"]["peername"]))
                if test_data["state"]["prefix"] == self.subnet_1 and test_data["state"]["peername"] == "ppa-vxb":
                    self.step.genStep("Subnets %s is learned from %s" % (test_data["state"]["prefix"], test_data["state"]["peername"]))

    def checkPeerPriority1(self):
        self.step.genStep(("Verify Peer Priority is changed 1 for " + lab_credentials.get('ip_3103') + "/24 and all route learned from Spoke1."))
        if 0 < self.vxoa_version <= 817:
            routes_data = applianceGetBySp(RestURL.SUBNETS_ALL, self.sps[0])
            routes_data_str = routes_data["peers"]
            for test_data in routes_data_str:
                if test_data["peerid"] == 2659070 and test_data["peername"] == "ppa-vxa":
                    assert_true(test_data["prio"] == 1)
        else:
            routes_data = applianceGetBySp(RestURL.SUBNETS3_ALL, self.sps[0])
            routes_data_str = routes_data["subnets"]["entries"]
            for test_data in routes_data_str:
                if test_data["state"]["prefix"] == self.subnet_1 and test_data["state"]["peername"] == "ppa-vxa":
                    assert_true(test_data["state"]["peerPriority"] == 1)

    def changeHostnameForSpoke1(self):
        self.step.genStep("Change Host-Name for Sopke1 ppa-vxa-NEW")
        data = {
            "hostname": "ppa-vxa-NEW"
        }
        ret = appliancePostBySp(RestURL.HOSTNAME, data, self.sps[1])
        self.step.genStep("Wait for 60s.")
        time.sleep(60)

    def checkNewNameUpdateInRouteTable(self):
        self.step.genStep("Check peer priority-1 with new host name update in Hub route table.")
        if 0 < self.vxoa_version <= 817:
            routes_data = applianceGetBySp(RestURL.SUBNETS_ALL, self.sps[0])
            routes_data_str = routes_data["peers"]
            for test_data in routes_data_str:
                if test_data["peerid"] == 2659070 and test_data["prio"] == 1:
                    assert_true(test_data["peername"] == "ppa-vxa-NEW")
                    self.step.genStep("peer priority-1 with new host name have update in Hub route table.")
        else:
            routes_data = applianceGetBySp(RestURL.SUBNETS3_ALL, self.sps[0])
            routes_data_str = routes_data["subnets"]["entries"]
            for test_data in routes_data_str:
                if test_data["state"]["peerid"] == 2659070 and test_data["state"]["learnedFromIp"] == (lab_credentials.get('ip_1056')):
                    assert_true(test_data["state"]["peername"] == "ppa-vxa-NEW")
                    self.step.genStep("peer priority-1 with new host name have update in Hub route table.")

    def changeHostnameBack(self):
        self.step.genStep("Change Host-Name for Sopke1 ppa-vxa")
        data = {
            "hostname": "ppa-vxa"
        }
        ret = appliancePostBySp(RestURL.HOSTNAME, data, self.sps[1])
        self.step.genStep("Wait for 60s.")
        time.sleep(60)

    def test_ConfigPeerPriorityChangeSpoke1HostnameVerifyHostnameUpdateInRouteTable(self):
        self.__configSystemOptimization()
        self.__configTunnels()
        self.__configSubnetSharing('enable')
        self.addRouteOnBothSpoke()
        self.checkLearnRouteOnHub()
        for sp, sess in enumerate(self.spsessions):
            self.__deletePeerPriority(sp)
        self.__configPeerPriorityOnHub()
        self.checkPeerPriority1()
        self.changeHostnameForSpoke1()
        self.checkNewNameUpdateInRouteTable()
        self.changeHostnameBack()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            resetTunnel(self.spsessions, self.sps)
            self.changeHostnameBack()
            # Config System Optimization
            self.__configSystemOptimization('enable')
            for sp,sess in enumerate(self.spsessions):
                self.__deletePeerPriority(sp)
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

