import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_dhcp_failover,
    pytest.mark.datapath_dhcp_failover,
    pytest.mark.test_dhcp_failover_config_verification_lan0_after_reboot
]
class TestDhcpFailoverConfigVerificationLan0AfterReboot(SystemVxoaDhcpFailoverTemp, TestCase):
    """
    VXOA-52589: dhcpfo_01: Verification of DHCP Failover Configuration on the LAN interfaces and validating the saved
    config after appliance is rebooted

    author: yizhang
    """

    def init(self):
        self.exp_config_primary = """authoritative;
        failover peer "dhcp-failover-lan0" {
          primary; 
          address %s; 
          port %s; 
          peer address %s; 
          peer port %s; 
          split %s; 
          mclt %s; 
          max-response-delay %s; 
          max-unacked-updates %s; 
          load balance max seconds %s; 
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
        }""" % (self.tb_params['ecva-lan0-ip'], self.my_port, self.tb_params['ecvc-lan0-ip'], self.peer_port,
                self.split, self.mclt, self.max_resp_delay, self.max_unack_updates, self.load_bal_max, self.subnet,
                self.tb_params['VRRP_LAN_IP'], self.subnet, self.subnet, self.ip_range[0], self.subnet,
                self.ip_range[1])

        self.exp_config_secondary = """authoritative;
        failover peer "dhcp-failover-lan0" {
          secondary; 
          address %s; 
          port %s; 
          peer address %s; 
          peer port %s; 
          max-response-delay %s; 
          max-unacked-updates %s; 
          load balance max seconds %s; 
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
        }""" % (self.tb_params['ecvc-lan0-ip'], self.peer_port, self.tb_params['ecva-lan0-ip'], self.my_port,
                self.max_resp_delay, self.max_unack_updates, self.load_bal_max, self.subnet,
                self.tb_params['VRRP_LAN_IP'], self.subnet, self.subnet, self.ip_range[0], self.subnet,
                self.ip_range[1])

    def test_dhcp_failover_config_verification_lan0_after_reboot(self):
        self.systemVxoaDhcpFailoverConfigVerificationTemp()
