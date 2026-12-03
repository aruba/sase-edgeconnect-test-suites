import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import random


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_31888
]
class Test_BGP_Bug_Fixed_31888(TestCase):
    """
    VXOA-45182: Subnet share metric for same prefix route
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['DC-ECV','Site2-ECV']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.dc_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.dc_lan0 = self.tb_params['dc-ecv-lan0-ip']
        self.s2_wan0 = self.tb_params['site2-ecv-wan0-ip']
        self.vr3_g1 = self.tb_params['VR3-G1']
        self.vr1_g2 = self.tb_params['VR1-G2']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # create tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['dc_s2', self.dc_wan0, self.s2_wan0, 0],
            ['s2_dc', self.s2_wan0, self.dc_wan0, 1]
        ]
        self.tunnels_count = [1, 1]
        # User subnet
        self.subnet_prefix = (lab_credentials.get('ip_2719') + '/32')
        self.subnet_metric = random.sample(range(1, 100 + 1), 2)
        self.beyond_817 = compareApplianceVersion(self.spsessions[0], '8.1.7')

    def __configTunnels(self):
        # Delete all exist tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, 15)
        # Create new ones
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active
        for num, sess in enumerate(self.spsessions):
            exp_count = self.tunnels_count[num]
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (exp_count, self.sp_name[num]))
            count = 0
            for j in range(10):
                response = sess.execute("show tunnel summary")
                response = response.split('----\r\n')[1]
                man_tunnel = []
                for i in response.split('\n'):
                    if not 'passThrough' in i:
                        man_tunnel.append(i)
                count = str(man_tunnel).count("Up - Active")
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == exp_count:
                    break
                time.sleep(10)
            assert_equal(count, exp_count)

    def test_BGP_Bug_Fixed_31888(self):
        if not self.beyond_817:
            self.step.genStep("The VXOA-31888 only affect 8.1.7+")
        else:
            self.step.genStep("Remove user subnet [%s] from appliance %s" % (self.subnet_prefix, self.sp_name[0]))
            self.spsessions[0].execute('no subnet %s' % self.subnet_prefix)
            self.spsessions[0].execute('no subnet %s nexthop %s' % (self.subnet_prefix, self.vr1_g2))
            self.spsessions[0].execute('no subnet %s nexthop %s' % (self.subnet_prefix, self.vr3_g1))
            time.sleep(10)

            self.step.genStep("Re-config same subnet with different metric as below")
            beyond_8173 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0333')))
            adv_bgp_key = 'advertize-routing' if not beyond_8173 else 'advertize-bgp'
            sess = self.spsessions[0]
            self.step.genStep("Subnet [%s] nexthop on LAN with metric [%s]" % (self.subnet_prefix, self.subnet_metric[0]))
            sess.execute('subnet %s nexthop %s' % (self.subnet_prefix, self.vr3_g1))
            sess.execute('subnet %s nexthop %s advertize enable' % (self.subnet_prefix, self.vr3_g1))
            sess.execute('subnet %s nexthop %s dir from-wan' % (self.subnet_prefix, self.vr3_g1))
            sess.execute('subnet %s nexthop %s %s enable' % (self.subnet_prefix, self.vr3_g1, adv_bgp_key))
            sess.execute('subnet %s nexthop %s metric %s' % (self.subnet_prefix, self.vr3_g1, self.subnet_metric[0]))

            self.step.genStep("Subnet [%s] nexthop on WAN with metric [%s]" % (self.subnet_prefix, self.subnet_metric[1]))
            sess.execute('subnet %s nexthop %s' % (self.subnet_prefix, self.vr1_g2))
            sess.execute('subnet %s nexthop %s advertize enable' % (self.subnet_prefix, self.vr1_g2))
            sess.execute('subnet %s nexthop %s dir from-lan' % (self.subnet_prefix, self.vr1_g2))
            sess.execute('subnet %s nexthop %s %s enable' % (self.subnet_prefix, self.vr1_g2, adv_bgp_key))
            sess.execute('subnet %s nexthop %s metric %s' % (self.subnet_prefix, self.vr1_g2, self.subnet_metric[1]))

            self.__configTunnels()

            self.step.genStep("Verify subnet [%s] should be subnet shared to remote appliance" % self.subnet_prefix)
            beyond_817 = compareApplianceVersion(self.spsessions[1], '8.1.7')
            act_metric = 50
            exp_metric = min(self.subnet_metric[0],self.subnet_metric[1])
            self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[1], self.tunnels[1][0])
            sp_subnet = self.BGPCli.getMaxSubnet(self.spsessions[1], 'learned')
            for i, row in enumerate(sp_subnet):
                subnet = row.strip().split(' ') if beyond_817 else row.strip().split(':')
                sn = [_f for _f in subnet if _f]
                is_subnet = True if sn[0][:1].isdigit() else False
                if is_subnet:
                    if sn[0] == self.subnet_prefix:
                        act_metric = int(sn[1])
                        self.step.genInfo("Found matched route: %s" % sn)
                        break
            self.step.genStep("Subnet metric: %s" % act_metric)
            self.step.genStep("Expected metric: %s" % exp_metric)
            assert_equal(act_metric, exp_metric)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep("Delete all exist tunnels")
            deleteTunnel(self.spsessions, 15)

            self.step.genStep("Remove user subnet [%s] from appliance %s" % (self.subnet_prefix, self.sp_name[0]))
            self.spsessions[0].execute('no subnet %s' % self.subnet_prefix)
            if self.beyond_817:
                self.spsessions[0].execute('no subnet %s nexthop %s' % (self.subnet_prefix, self.vr1_g2))
                self.spsessions[0].execute('no subnet %s nexthop %s' % (self.subnet_prefix, self.vr3_g1))
            time.sleep(10)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)