import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import random


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_22592
]
class Test_BGP_Bug_Fixed_22592(TestCase):
    """
    VXOA-45456: Auto subnet support to add lan-local and/or wan-local subnets only
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['DC-ECV', 'Site2-ECV']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.dc_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.dc_lan0 = self.tb_params['dc-ecv-lan0-ip']
        self.dc_wan1 = self.tb_params['dc-ecv-wan1-ip']
        self.dc_lan1 = self.tb_params['dc-ecv-lan1-ip']
        self.s2_wan0 = self.tb_params['site2-ecv-wan0-ip']
        # Auto Subnet
        self.dc_wan0_sn = re.findall(r'.*\.', self.dc_wan0)[0] + '0/24'
        self.dc_wan1_sn = re.findall(r'.*\.', self.dc_wan1)[0] + '0/24'
        self.dc_lan0_sn = re.findall(r'.*\.', self.dc_lan0)[0] + '0/24'
        self.dc_lan1_sn = re.findall(r'.*\.', self.dc_lan1)[0] + '0/24'
        self.beyond_814 = compareApplianceVersion(self.spsessions[0], '8.1.4')
        # create tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['dc_s2', self.dc_wan0, self.s2_wan0, 0],
            ['s2_dc', self.s2_wan0, self.dc_wan0, 1]
        ]
        self.tunnels_count = [1, 1]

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
                count = response.count("Up - Active")
                count1= response.count("passThrough")
                act_count = count - count1
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if act_count == exp_count:
                    break
                time.sleep(10)
            assert_equal(act_count, exp_count)

    def test_BGP_Bug_Fixed_22592(self):
        self.__configTunnels()

        configSubnetsSharing(self.spsessions[0], 'enable')
        configSubnetsSharing(self.spsessions[1], 'enable')

        self.step.genStep("Disable 'Automatically advertise local WAN subnets'")
        configLocalSubnetsSharing(self.spsessions[0], 'disable', 'wan')
        time.sleep(10)

        self.step.genStep("Disable 'Automatically advertise local LAN subnets'")
        configLocalSubnetsSharing(self.spsessions[0], 'disable', 'lan')
        time.sleep(20)

        if not self.beyond_814:
            self.step.genStep("The VXOA-22592 only affect 8.1.4+")
            self.step.genStep("Disable 'Automatically advertise local WAN subnets'")
            configLocalSubnetsSharing(self.spsessions[0], 'disable', 'wan')
            time.sleep(20)
            self.step.genStep("Verify local subnet should NOT present on remote appliance")
            self.step.genStep("Verify local subnet should NOT present on remote appliance")
            ret = self.spsessions[1].execute('show subnet learned')
            assert_true(self.dc_wan0_sn not in ret and self.dc_wan1_sn not in ret)
            assert_true(self.dc_lan0_sn not in ret and self.dc_lan1_sn not in ret)

            self.step.genStep("Enable 'Automatically include local LAN subnets'")
            configLocalSubnetsSharing(self.spsessions[0], 'enable')
            time.sleep(20)

            self.step.genStep("Verify local subnet should present on remote appliance")
            ret = self.spsessions[1].execute('show subnet learned')
            assert_true(self.dc_wan0_sn in ret and self.dc_wan1_sn in ret)
            assert_true(self.dc_lan0_sn in ret and self.dc_lan1_sn in ret)

            self.step.genStep("Configuration of the global auto-subnet metric should be OK")
            ret = self.spsessions[0].execute('system auto-subnet add-local metric 50')
            assert_true('Unrecognized command' not in ret)
        else:
            self.step.genStep("Disable 'Automatically advertise local LAN subnets'")
            configLocalSubnetsSharing(self.spsessions[0],'disable','lan')
            time.sleep(20)

            self.step.genStep("Verify LAN side subnet should NOT present on remote appliance")
            ret1 = self.spsessions[1].execute('show subnet learned')
            assert_true(self.dc_lan0_sn not in ret1 and self.dc_lan1_sn not in ret1)

            self.step.genStep("Disable 'Automatically advertise local WAN subnets'")
            configLocalSubnetsSharing(self.spsessions[0], 'disable', 'wan')
            time.sleep(20)

            self.step.genStep("Verify WAN side subnet should NOT present on remote appliance")
            ret2 = self.spsessions[1].execute('show subnet learned')
            assert_true(self.dc_wan0_sn not in ret2 and self.dc_wan1_sn not in ret2)

            self.step.genStep("Enable 'Automatically advertise local LAN subnets'")
            configLocalSubnetsSharing(self.spsessions[0], 'enable', 'lan')
            time.sleep(20)

            self.step.genStep("Verify LAN side subnet should present on remote appliance")
            ret3 = self.spsessions[1].execute('show subnet learned')
            assert_true(self.dc_lan0_sn in ret3 and self.dc_lan1_sn in ret3)

            self.step.genStep("Enable 'Automatically advertise local WAN subnets'")
            configLocalSubnetsSharing(self.spsessions[0], 'enable', 'wan')
            time.sleep(20)

            self.step.genStep("Verify WAN side subnet should present on remote appliance")
            ret4 = self.spsessions[1].execute('show subnet learned')
            assert_true(self.dc_wan0_sn in ret4 and self.dc_wan1_sn in ret4)

            self.step.genStep("Configuration of the global auto-subnet metric should be OK")
            ret5 = self.spsessions[0].execute('system auto-subnet add-local metric 50')
            assert_true('Unrecognized command' not in ret5)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep("Delete all exist tunnels")
            deleteTunnel(self.spsessions, 15)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)