import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_dhcp_failover,
    pytest.mark.datapath_dhcp_failover,
    pytest.mark.test_dhcp_failover_config_verification_lan0_lan0vlan_after_reboot
]
class TestDhcpFailoverConfigVerificationLan0Lan0VlanAfterReboot(SystemVxoaDhcpFailoverTemp, TestCase):
    """
    VXOA-52590: dhcpfo_02: Verification of DHCP Failover Pool configuration for LAN interfaces and validating the saved
    config after appliance is rebooted

    author: yizhang
    """

    def init(self):
        self.vlan_subnet = re.findall(r'.*\.', self.tb_params['ecva-lan0-vlan-ip'])[0]
        self.exp_config_primary = """authoritative;
             failover peer "dhcp-failover-lan0" {
                 primary; 
                 address %s; 
                 port 647; 
                 peer address %s; 
                 peer port 647; 
                 split 128; 
                 mclt 3600; 
                 max-response-delay 10; 
                 max-unacked-updates 10; 
                 load balance max seconds 5; 
             }
            subnet %s0 netmask 255.255.255.0 {
                 option routers  %s;
                 option subnet-mask  255.255.255.0;
                 option broadcast-address %s255;
            pool {
                 failover peer "dhcp-failover-lan0";
                 #config for interface lan0
                 deny dynamic bootp clients;
                 range %s%s  %s%s;
                 }
                 option domain-name-servers  <redacted-ip>;
                 default-lease-time  3600;
                 max-lease-time  3600;
        }
            subnet %s0 netmask 255.255.255.0 {
                 option routers  %s;
                 option subnet-mask  255.255.255.0;
                 option broadcast-address %s255;
                 pool {
                         failover peer "dhcp-failover-lan0";
                         #config for interface lan0.%s
                         deny dynamic bootp clients;
                         range %s%s  %s%s;
                         }
                         option domain-name-servers  <redacted-ip>;
                         default-lease-time  3600;
                         max-lease-time  3600;
            }""" % (self.tb_params['ecva-lan0-ip'], self.tb_params['ecvc-lan0-ip'], self.subnet,
                    self.tb_params['VRRP_LAN_IP'], self.subnet,
                    self.subnet, self.ip_range[0], self.subnet, self.ip_range[1],
                    self.vlan_subnet, self.tb_params['VRRP_LAN0_VLAN_IP'], self.vlan_subnet, self.tb_params['ecva-lan0-vlan-id'],
                    self.vlan_subnet, self.ip_range[0], self.vlan_subnet, self.ip_range[1])

        self.exp_config_secondary = """authoritative;
             failover peer "dhcp-failover-lan0" {
                 secondary; 
                 address %s; 
                 port 647; 
                 peer address %s; 
                 peer port 647; 
                 max-response-delay 10; 
                 max-unacked-updates 10; 
                 load balance max seconds 5; 
             }
             subnet %s0 netmask 255.255.255.0 {
                option routers  %s;
                option subnet-mask  255.255.255.0;
                option broadcast-address %s255;
             pool {
                failover peer "dhcp-failover-lan0";
                #config for interface lan0
                deny dynamic bootp clients;
                range %s%s  %s%s;
                }
                option domain-name-servers  <redacted-ip>;
                default-lease-time  3600;
                max-lease-time  3600;
        }
            subnet %s0 netmask 255.255.255.0 {
                option routers  %s;
                option subnet-mask  255.255.255.0;
                option broadcast-address %s255;
                pool {
                    failover peer "dhcp-failover-lan0";
                    #config for interface lan0.%s
                    deny dynamic bootp clients;
                    range %s%s  %s%s;
                    }
                    option domain-name-servers  <redacted-ip>;
                    default-lease-time  3600;
                    max-lease-time  3600;
        }""" % (self.tb_params['ecvc-lan0-ip'], self.tb_params['ecva-lan0-ip'], self.subnet,
                self.tb_params['VRRP_LAN_IP'], self.subnet,
                self.subnet, self.ip_range[0], self.subnet, self.ip_range[1],
                self.vlan_subnet, self.tb_params['VRRP_LAN0_VLAN_IP'], self.vlan_subnet, self.tb_params['ecva-lan0-vlan-id'],
                self.vlan_subnet, self.ip_range[0], self.vlan_subnet, self.ip_range[1])
        self.process_interface = 'lan0 lan0.%s' % self.tb_params['ecva-lan0-vlan-id']

    def test_dhcp_failover_config_verification_lan0_lan0vlan_after_reboot(self):
        self.addVlanInterfaces()
        self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0', lan_ip=self.tb_params['ecva-lan0-vlan-ip'], gw=[self.tb_params['VRRP_LAN0_VLAN_IP']])
        self.configureDhcpServerOnLan(nepk=self.ecvc_ne, interface='lan0', lan_ip=self.tb_params['ecvc-lan0-vlan-ip'], gw=[self.tb_params['VRRP_LAN0_VLAN_IP']])
        self.configureDhcpFailoverOnLan(nepk=self.ecva_ne, interface='lan0', my_ip=self.tb_params['ecva-lan0-vlan-ip'],
                                        enable=True)
        self.configureDhcpFailoverOnLan(nepk=self.ecvc_ne, interface='lan0', my_ip=self.tb_params['ecvc-lan0-vlan-ip'],
                                        enable=True)
        self.systemVxoaDhcpFailoverConfigVerificationTemp()

    def addVlanInterfaces(self):
        self.step.genStep("Add vlan interfaces to lan0.")
        self.spsessions[0].execute(("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s") % (self.tb_params['ecva-lan0-vlan-ip'], self.tb_params['ecva-lan0-vlan-id']))
        self.spsessions[1].execute(("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s") % (self.tb_params['ecvc-lan0-vlan-ip'], self.tb_params['ecvc-lan0-vlan-id']))
