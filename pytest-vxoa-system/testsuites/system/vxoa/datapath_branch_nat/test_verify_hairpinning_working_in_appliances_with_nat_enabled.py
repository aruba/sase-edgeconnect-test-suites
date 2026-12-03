import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_verify_hairpinning_working_in_appliances_with_nat_enabled,
    pytest.mark.datapath_branch_nat_mini
]
class TestHairpinningWorkingInAppliancesWithNATEnabled(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53403:Verify that hairpinning is working between the Ecorg appliances with NAT enabled
    author: Roxanne
    """
    def init_sps(self):
        self.sps_name = ['AutoSFW4-ECVB', 'AutoSFW4-ECVA', 'AutoSFW4-ECVC']
        self.tgs = createSpecificTgInfos(['tgb1', 'tga1', 'tgc1'], 'full')
        self.tgb = self.tgs[0]
        self.tga = self.tgs[1]

    def init(self):
        self.src_subnet = self.tgb['datapath_ip'] + '/32'
        self.dst_subnet = self.tga['datapath_ip'] + '/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

    def configNATPool(self, sp):
        pass

    def test_verify_hairpinning_working_in_appliances_with_nat_enabled(self):
        self.systemVxoaBranchNatTemp()

    def configureProtocals(self):
        # set ecvc as hub
        self.setHubAppliance(2)

    def after(self):
        self.setHubAppliance(-1)

    def setHubAppliance(self, sp):
        # remove subnects 0.0.0.0/0 from all the other sps
        self.step.genStep(("Remove subnets 0.0.0.0/0 from all the other sps"))
        for num, sess in enumerate(self.spsessions):
            sess.execute(('no subnet 0.0.0.0/0'))
        if sp >= 0:
            # set given sp as hub and advertising 0.0.0.0/0
            self.step.genStep(("set %s as hub and advertising 0.0.0.0/0") % self.sps_name[sp])
            self.spsessions[sp].execute(('subnet 0.0.0.0/0 %s') % self.advertize)

    def configSubnetSharing(self):
        configLocalSubnetsSharing(self.spsessions[0], status='enable')
        configLocalSubnetsSharing(self.spsessions[1], status='enable')
        configLocalSubnetsSharing(self.spsessions[2], status='enable')
        time.sleep(10)

    def createTunnels(self):
        spb_wan0 = self.tb_para['ecvb-wan0-ip']
        spa_wan0 = self.tb_para['ecva-wan0-ip']
        spc_wan0 = self.tb_para['ecvc-wan0-ip']
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['c2b', spc_wan0, spb_wan0, 2],
            ['c2a', spc_wan0, spa_wan0, 2],
            ['b2c', spb_wan0, spc_wan0, 0],
            ['a2c', spa_wan0, spc_wan0, 1]
        ]
        # tunnels count
        self.tunnels_count = [1, 1, 2]
        self.tunnel_names = ['b2c']
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        time.sleep(20)

        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sps_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto gre" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s ipsec enable" % tn[0])
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active

        for num, sess in enumerate(self.spsessions):
            exp_count = self.tunnels_count[num]
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (exp_count, self.sps_name[num]))
            count = 0
            for j in range(30):
                response = sess.execute("show tunnel summary")
                count1 = response.count("Up - Active")
                count2 = response.count("passThrough_")
                count = count1 - count2
                self.step.genInfo("%s tunnels are created and up/active except passThrough tunnels.." % count)
                if count == exp_count:
                    break
                time.sleep(10)
            assert_equal(count, exp_count)

