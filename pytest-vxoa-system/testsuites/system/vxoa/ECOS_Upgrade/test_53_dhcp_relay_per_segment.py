import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import re


BASE_VERSION = os.environ['BASE_VXOA_BRANCH']


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.test_53_dhcp_relay_per_segment,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_3_4_0,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0425') + "_96694"), reason='Test disabled for this version')
]
class test_53_dhcp_relay_per_segment(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: vasundhara
    Features: ICSA_DoSManagement_and_TCPHalfOpenSupport
    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version = os.environ['VXOA_BRANCH']
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(
            sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")

        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_vrfs = self.drive_data['dep_vrfs']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.dep_zones = self.drive_data['dep_zones']
        self.vrs_name = []
        self.sps_name = []
        self.tgs_name = []

    def test_53_dhcp_relay_per_segment(self):
        self.sps_name = ['ecve1','ecvb2','ecvd1']
        self.tgs_name = ['TGB3','TGE1','TGD2']
        self.init()
        self.step.genStep('Verify DHCP relay per segment in tgb3 and tgd2 ')
        self.tgs[2]['tgsess'].execute('timeout 30 tcpdump -nn -i eth1 -v  > file.txt &')
        self.tgs[0]['tgsess'].execute('dhclient -r eth1.55')
        self.tgs[0]['tgsess'].execute('dhclient eth1.55')
        time.sleep(30)
        out = self.tgs[2]['tgsess'].execute('cat file.txt')
        assert_true("DHCP-Message (53), length 1: Discover" in out )
        assert_true("DHCP-Message (53), length 1: Offer" in out)
        assert_true("DHCP-Message (53), length 1: Request" in out)
        assert_true("DHCP-Message (53), length 1: ACK" in out)
        self.tgs[2]['tgsess'].execute('rm-rf file.txt')
        self.tgs[2]['tgsess'].execute("killall tcpdump")

        output_ip = self.tgs[0]['tgsess'].execute('ip a show eth1.55')
        ip=re.findall("inet 10.27.220.", output_ip)
        assert_true(len(ip)==2)
        assert_true("secondary dynamic eth1.55" in output_ip)

        res = self.tgs[2]['tgsess'].execute("cat /var/lib/dhcpd/dhcpd.leases")
        ip = re.findall("lease 10.27.220.", res)
        assert_true(len(ip) >= 2)

        self.step.genStep('Verify that the client is not getting renewed of IP address after changing the DHCP server side VRF from Red to Blue or Green')  ## client
        self.lan2_55 = [
            {"phy_interface": 'lan2',
             "vrf": 'Default',
             "zone": "Default",
             "vlan": 55
             }]

        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=['lan2'], vrfs=['Default'],
                                           sub_int_update=True, sub_interfaces=self.lan2_55)
        self.step.genStep('Verify DHCP relay per segment in tgb3 and tgd2 after chnging segment')
        self.tgs[2]['tgsess'].execute('timeout 30 tcpdump -nn -i eth1 -v  > file.txt &')
        self.tgs[0]['tgsess'].execute('dhclient -r eth1.55')
        self.tgs[0]['tgsess'].execute('dhclient eth1.55')
        time.sleep(30)
        out = self.tgs[2]['tgsess'].execute('cat file.txt')

        assert_false("DHCP-Message (53), length 1: Discover" in out )
        assert_false("DHCP-Message (53), length 1: Offer" in out)
        assert_false("DHCP-Message (53), length 1: Request" in out)
        assert_false("DHCP-Message (53), length 1: ACK" in out)
        self.tgs[2]['tgsess'].execute('rm-rf file.txt')
        self.tgs[2]['tgsess'].execute("killall tcpdump")

        output_ip = self.tgs[0]['tgsess'].execute('ip a show eth1.55')
        ip=re.findall("inet 10.27.220.", output_ip)
        assert_true(len(ip)>=1)

        self.edit_lan2_55 = [
            {"phy_interface": 'lan2',
             "vrf": 'shritest',
             "zone": "Default",
             "vlan": 55
             }]
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=['lan2'], vrfs=['shritest'],
                                           sub_int_update=True, sub_interfaces=self.edit_lan2_55)



        self.step.genStep('Verify DHCP relay per segment in tge1 and tgb3 ')  ## client
        #self.tgs[2]['tgsess'].execute("systemctl restart dhcpd.service")
        #time.sleep(10)## server
        self.tgs[1]['tgsess'].execute('timeout 30 tcpdump -nn -i eth1 -v  > file.txt &')
        self.tgs[0]['tgsess'].execute('dhclient -r eth1')
        self.tgs[0]['tgsess'].execute('dhclient eth1')
        time.sleep(30)
        out = self.tgs[1]['tgsess'].execute('cat file.txt')
        assert_true("DHCP-Message (53), length 1: Discover" in out )
        assert_true("DHCP-Message (53), length 1: Offer" in out)
        assert_true("DHCP-Message (53), length 1: Request" in out)
        assert_true("DHCP-Message (53), length 1: ACK" in out)
        self.tgs[2]['tgsess'].execute('rm-rf file.txt')
        self.tgs[2]['tgsess'].execute("killall tcpdump")

        output_ip = self.tgs[0]['tgsess'].execute('ip a show eth1')
        ip=re.findall("inet 10.27.230.", output_ip)
        assert_true(len(ip)==2)
        assert_true("secondary dynamic eth1" in output_ip)

        res = self.tgs[1]['tgsess'].execute("cat /var/lib/dhcpd/dhcpd.leases")
        ip = re.findall("lease 10.27.230.", res)
        assert_true(len(ip) >= 1)

        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=["lan2"], vrfs=["Default"],zones=["Default"])
        self.tgs[1]['tgsess'].execute('timeout 60 tcpdump -nn -i eth1 -v  > file.txt &')
        self.tgs[0]['tgsess'].execute('dhclient -r eth1')
        self.tgs[0]['tgsess'].execute('dhclient eth1')
        time.sleep(20)
        out = self.tgs[1]['tgsess'].execute('cat file.txt')

        assert_false("DHCP-Message (53), length 1: Discover" in out )
        assert_false("DHCP-Message (53), length 1: Offer" in out)
        assert_false("DHCP-Message (53), length 1: Request" in out)
        assert_false("DHCP-Message (53), length 1: ACK" in out)
        self.tgs[2]['tgsess'].execute('rm-rf file.txt')
        self.tgs[2]['tgsess'].execute("killall tcpdump")

        output_ip = self.tgs[0]['tgsess'].execute('ip a show eth1')
        ip=re.findall("inet 10.27.230.", output_ip)
        assert_true(len(ip)>=1)

        ## teardown



    def tearDown(self):

        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=["lan2"], vrfs=["dhcprelay"],
                                           zones=["Default"])

