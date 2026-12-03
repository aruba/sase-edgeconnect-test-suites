import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import random
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_peer_priority,
    pytest.mark.peer_priority,
    pytest.mark.TestViewPeerPriorityListOnCli
]
class TestViewPeerPriorityListOnCli(TestCase):
    """
    vxoa-3815:View peer-priority list on CLI
    author: jhuang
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
        self.exp_tn = [2,1,1]

    def __configSystemOptimization(self, status='disable'):
        for sp,sess in enumerate(self.spsessions):
            self.step.genStep("%s 'IP Id auto optimization' and 'TCP auto optimization' on %s" % (status,self.sp_name[sp]))
            sess.execute('system auto-ipid %s' % status)
            sess.execute('system auto-syn  %s' % status)
            sess.execute("write memory")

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

    def __verifyPeerPriority(self):
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("View and verify Peer Priority List on %s" % self.sp_name[sp])
            response = sess.execute("show system peer-list")
            peer_cnt = int(re.findall(r'Endpoints count:\s*(\d+)', response, re.M)[0])
            self.step.genInfo("Endpoints count: %s" % peer_cnt)
            if peer_cnt >=1:
                self.step.genInfo("Found %s of peers." % peer_cnt)
            else:
                self.step.genInfo("No tunnel/peer or tunnel down.")

    def test_ViewPeerPriorityListOnCli(self):
        # Config System Optimization
        self.__configSystemOptimization()
        # Config Tunnels
        self.__configTunnels()
        # Enable Subnet Sharing
        self.__configSubnetSharing('enable')
        # Verify Peer Priority List
        self.__verifyPeerPriority()
        
    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            resetTunnel(self.spsessions, self.sps)
            # Config System Optimization
            self.__configSystemOptimization('enable')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)