import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import random
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_peer_priority,
    pytest.mark.peer_priority,
    pytest.mark.TestConfigurePeerPriorityListVerify0NotAllowConfigOnAppliance
]
class TestConfigurePeerPriorityListVerify0NotAllowConfigOnAppliance(TestCase):
    """
    TE-555: Automation task for customer defect VXOA-44798 Peer priority of 0 accepted via template and directly but not honored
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

    def __configPeerPriorityWithPriority0(self, sp):
        self.step.genStep("Configure Peer Priority List With Priority 0 on %s" % self.sp_name[sp])
        """
        peerdata = {
            "ppa-vxa": 0
        }
        ret = appliancePostBySp(RestURL.PEER_PRIORITY, peerdata, self.sps[0])
        
        """
        output = self.spsessions[sp].execute("system peer-list %s %s" % (self.peer_priority[sp][0], 0))
        assert_true("Value must be between 1 and 1024" in output)

    def __configPeerPriority(self, sp):
        self.step.genStep("Configure Peer Priority List on %s" % self.sp_name[sp])
        self.spsessions[sp].execute("system peer-list %s %s" %(self.peer_priority[sp][0], self.peer_priority[sp][1]))

    def __verifyPeerPriority(self, sp):
        self.step.genStep("View and verify Peer Priority List on %s" % self.sp_name[sp])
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
                    if peer_name == self.peer_priority[sp][0]:
                        assert_equal(peer_priority, self.peer_priority[sp][1])
        else:
            self.step.genInfo("No tunnel/peer or tunnel down.")

    def test_ConfigurePeerPriorityListVerify0NotAllowConfigOnAppliance(self):
        self.__configSystemOptimization()
        self.__configTunnels()
        self.__configSubnetSharing('enable')
        for sp, sess in enumerate(self.spsessions):
            self.__deletePeerPriority(sp)
            self.__configPeerPriorityWithPriority0(sp)
            self.__configPeerPriority(sp)
            self.__verifyPeerPriority(sp)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            resetTunnel(self.spsessions, self.sps)
            # Config System Optimization
            self.__configSystemOptimization('enable')
            for sp,sess in enumerate(self.spsessions):
                self.__deletePeerPriority(sp)
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)