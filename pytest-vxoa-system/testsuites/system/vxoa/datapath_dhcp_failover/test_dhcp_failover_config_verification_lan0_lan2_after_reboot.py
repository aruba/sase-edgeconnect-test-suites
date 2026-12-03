import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_dhcp_failover,
    pytest.mark.datapath_dhcp_failover,
    pytest.mark.test_dhcp_failover_config_verification_lan0_lan2_after_reboot
]
class TestDhcpFailoverConfigVerificationLan0Lan2AfterReboot(SystemVxoaDhcpFailoverTemp, TestCase):
    """
    VXOA-52659: dhcpfo_03: Verification of DHCP Failover Group config per physical LAN interface and validating the saved config
    after appliance is rebooted

    author: yizhang
    """

    def init(self):
        self.exp_config_primary = """authoritative;
failover peer "dhcp-failover-lan0" {
 primary; 
 address <redacted-ip>; 
 port 647; 
 peer address <redacted-ip>; 
 peer port 647; 
 split 128; 
 mclt 3600; 
 max-response-delay 10; 
 max-unacked-updates 10; 
 load balance max seconds 5; 
}
failover peer "dhcp-failover-lan2" {
 primary; 
 address <redacted-ip>; 
 port 647; 
 peer address <redacted-ip>; 
 peer port 647; 
 split 128; 
 mclt 3600; 
 max-response-delay 10; 
 max-unacked-updates 10; 
 load balance max seconds 5; 
}
subnet <redacted-ip> netmask 255.255.255.0 {
  option routers  <redacted-ip>;
  option subnet-mask  255.255.255.0;
  option broadcast-address <redacted-ip>;
   pool {
    failover peer "dhcp-failover-lan0";
    #config for interface lan0
    deny dynamic bootp clients;
    range <redacted-ip>  <redacted-ip>;
    }
    option domain-name-servers  <redacted-ip>;
    default-lease-time  3600;
    max-lease-time  3600;
}
subnet <redacted-ip> netmask 255.255.255.0 {
  option routers  <redacted-ip>;
  option subnet-mask  255.255.255.0;
  option broadcast-address <redacted-ip>;
   pool {
    failover peer "dhcp-failover-lan2";
    #config for interface lan2
    deny dynamic bootp clients;
    range <redacted-ip>  <redacted-ip>;
    }
    option domain-name-servers  <redacted-ip>;
    default-lease-time  3600;
    max-lease-time  3600;
}"""
        self.exp_config_secondary = """authoritative;
failover peer "dhcp-failover-lan0" {
 secondary; 
 address <redacted-ip>; 
 port 647; 
 peer address <redacted-ip>; 
 peer port 647; 
 max-response-delay 10; 
 max-unacked-updates 10; 
 load balance max seconds 5; 
}
failover peer "dhcp-failover-lan2" {
 secondary; 
 address <redacted-ip>; 
 port 647; 
 peer address <redacted-ip>; 
 peer port 647; 
 max-response-delay 10; 
 max-unacked-updates 10; 
 load balance max seconds 5; 
}
subnet <redacted-ip> netmask 255.255.255.0 {
  option routers  <redacted-ip>;
  option subnet-mask  255.255.255.0;
  option broadcast-address <redacted-ip>;
   pool {
    failover peer "dhcp-failover-lan0";
    #config for interface lan0
    deny dynamic bootp clients;
    range <redacted-ip>  <redacted-ip>;
    }
    option domain-name-servers  <redacted-ip>;
    default-lease-time  3600;
    max-lease-time  3600;
}
subnet <redacted-ip> netmask 255.255.255.0 {
  option routers  <redacted-ip>;
  option subnet-mask  255.255.255.0;
  option broadcast-address <redacted-ip>;
   pool {
    failover peer "dhcp-failover-lan2";
    #config for interface lan2
    deny dynamic bootp clients;
    range <redacted-ip>  <redacted-ip>;
    }
    option domain-name-servers  <redacted-ip>;
    default-lease-time  3600;
    max-lease-time  3600;
}"""
        self.ecva_lan2_ip = '%s11' % re.findall(r'.*\.', self.tb_params['ecvc-lan2-ip'])[0]
        self.ecvc_lan2_ip = self.tb_params['ecvc-lan2-ip']
        self.process_interface = 'lan0 lan2'

    def test_dhcp_failover_config_verification_lan0_lan2_after_reboot(self):
        self.addInterfaces()
        self.configDhcpServerOnLan2()
        self.configureDhcpFailoverOnLan(nepk=self.ecva_ne, interface='lan2', my_ip=self.ecva_lan2_ip,
                                        peer_ip=self.ecvc_lan2_ip, role='primary', enable=True)
        self.configureDhcpFailoverOnLan(nepk=self.ecvc_ne, interface='lan2', my_ip=self.ecvc_lan2_ip,
                                        peer_ip=self.ecva_lan2_ip, role='secondary', enable=True)
        self.systemVxoaDhcpFailoverConfigVerificationTemp()

    def addInterfaces(self):
        self.step.genStep("Add interface lan2 on appliances.")
        self.spsessions[0].execute("system router rtr5 create interface lan2 lan")
        self.spsessions[0].execute(("system router rtr5 ip %s /24 nexthop 0.0.0.0 vlan 0") % self.ecva_lan2_ip)
        self.spsessions[1].execute("system router rtr5 create interface lan2 lan")
        self.spsessions[1].execute(("system router rtr5 ip %s /24 nexthop 0.0.0.0 vlan 0") % self.ecvc_lan2_ip)

    def configDhcpServerOnLan2(self):
        self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan2', lan_ip=self.ecva_lan2_ip, gw=[self.tb_params['VRRP_LAN2_IP']])
        self.configureDhcpServerOnLan(nepk=self.ecvc_ne, interface='lan2', lan_ip=self.ecvc_lan2_ip, gw=[self.tb_params['VRRP_LAN2_IP']])
