import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_dhcp_failover,
    pytest.mark.datapath_dhcp_failover,
    pytest.mark.test_dhcp_failover_config_verification_lan0vlan_modification_from_gms_same_with_app_after_reboot
]
class TestDhcpFailoverConfigVerificationLan0VlanModificationFromGmsSameWithAppAfterReboot(SystemVxoaDhcpFailoverTemp, TestCase):
    """
    VXOA-52722: dhcpfo_05: Verification of DHCP Failover Configuration from the Orchestrator and validation of the same

    author: yizhang
    """

    def init(self):
        self.mclt_new = random.randint(1, 4294967295)
        self.split_new = random.randint(1, 255)
        self.max_resp_delay_new = random.randint(1, 4294967295)
        self.max_unack_updates_new = random.randint(1, 4294967295)
        self.load_bal_max_new = random.randint(1, 4294967295)
        self.my_port_new = random.randint(1, 65535)
        self.peer_port_new = self.my_port_new
        self.process_interface = "lan0 lan0.%s" % self.tb_params['ecva-lan0-vlan-id']
        self.exp_config_primary = """authoritative;
failover peer "dhcp-failover-lan0" {
 primary; 
 address <redacted-ip>; 
 port %s; 
 peer address <redacted-ip>; 
 peer port %s; 
 split %s; 
 mclt %s; 
 max-response-delay %s; 
 max-unacked-updates %s; 
 load balance max seconds %s; 
}
subnet <redacted-ip> netmask 255.255.255.0 {
  option routers  <redacted-ip>;
  option subnet-mask  255.255.255.0;
  option broadcast-address <redacted-ip>;
   pool {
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
    failover peer "dhcp-failover-lan0";
    #config for interface lan0.24
    deny dynamic bootp clients;
    range <redacted-ip>  <redacted-ip>;
    }
    option domain-name-servers  <redacted-ip>;
    default-lease-time  3600;
    max-lease-time  3600;
}""" % (self.my_port_new, self.peer_port_new, self.split_new, self.mclt_new, self.max_resp_delay_new,
        self.max_unack_updates_new, self.load_bal_max_new)

        self.exp_config_secondary = """authoritative;
failover peer "dhcp-failover-lan0" {
 secondary; 
 address <redacted-ip>; 
 port %s; 
 peer address <redacted-ip>; 
 peer port %s; 
 max-response-delay %s; 
 max-unacked-updates %s; 
 load balance max seconds %s; 
}
subnet <redacted-ip> netmask 255.255.255.0 {
  option routers  <redacted-ip>;
  option subnet-mask  255.255.255.0;
  option broadcast-address <redacted-ip>;
   pool {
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
    failover peer "dhcp-failover-lan0";
    #config for interface lan0.24
    deny dynamic bootp clients;
    range <redacted-ip>  <redacted-ip>;
    }
    option domain-name-servers  <redacted-ip>;
    default-lease-time  3600;
    max-lease-time  3600;
}""" % (self.my_port_new, self.peer_port_new, self.max_resp_delay_new, self.max_unack_updates_new,
        self.load_bal_max_new)
        self.exp_config_primary_no_server = """authoritative;
failover peer "dhcp-failover-lan0" {
 primary; 
 address <redacted-ip>; 
 port %s; 
 peer address <redacted-ip>; 
 peer port %s; 
 split %s; 
 mclt %s; 
 max-response-delay %s; 
 max-unacked-updates %s; 
 load balance max seconds %s; 
}
subnet <redacted-ip> netmask 255.255.255.0 {
  option routers  <redacted-ip>;
  option subnet-mask  255.255.255.0;
  option broadcast-address <redacted-ip>;
   pool {
    range <redacted-ip>  <redacted-ip>;
    }
    option domain-name-servers  <redacted-ip>;
    default-lease-time  3600;
    max-lease-time  3600;
}
""" % (self.my_port_new, self.peer_port_new, self.split_new, self.mclt_new, self.max_resp_delay_new,
        self.max_unack_updates_new, self.load_bal_max_new)

        self.exp_config_secondary_no_server = """authoritative;
failover peer "dhcp-failover-lan0" {
 secondary; 
 address <redacted-ip>; 
 port %s; 
 peer address <redacted-ip>; 
 peer port %s; 
 max-response-delay %s; 
 max-unacked-updates %s; 
 load balance max seconds %s; 
}
subnet <redacted-ip> netmask 255.255.255.0 {
  option routers  <redacted-ip>;
  option subnet-mask  255.255.255.0;
  option broadcast-address <redacted-ip>;
   pool {
    range <redacted-ip>  <redacted-ip>;
    }
    option domain-name-servers  <redacted-ip>;
    default-lease-time  3600;
    max-lease-time  3600;
}""" % (self.my_port_new, self.peer_port_new, self.max_resp_delay_new, self.max_unack_updates_new,
        self.load_bal_max_new)

    def test_dhcp_failover_config_verification_lan0vlan_modification_from_gms_same_with_app_after_reboot(self):
        self.addVlanInterfaces()
        self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0', lan_ip=self.tb_params['ecva-lan0-vlan-ip'],
                                      gw=[self.tb_params['VRRP_LAN0_VLAN_IP']])
        self.configureDhcpServerOnLan(nepk=self.ecvc_ne, interface='lan0', lan_ip=self.tb_params['ecvc-lan0-vlan-ip'],
                                      gw=[self.tb_params['VRRP_LAN0_VLAN_IP']])
        self.configureDhcpFailoverOnLan(nepk=self.ecva_ne, interface='lan0', my_ip=self.tb_params['ecva-lan0-vlan-ip'],
                                        peer_ip=self.tb_params['ecvc-lan0-vlan-ip'], role='primary', enable=True)
        self.configureDhcpFailoverOnLan(nepk=self.ecvc_ne, interface='lan0', my_ip=self.tb_params['ecvc-lan0-vlan-ip'],
                                        peer_ip=self.tb_params['ecvc-lan0-vlan-ip'], role='secondary', enable=True)
        pids_orig = self.verifyDHCPServerProcessStarted()

        self.step.genStep("Modify the DHCP Failover configuration for different parameters like 'Port number', "
                          "'MCLT' value, 'Split' Index, 'Max Response Delay' etc.")
        self.configureDhcpFailoverOnLan(nepk=self.ecva_ne, interface='lan0', my_ip=self.tb_params['ecva-lan0-vlan-ip'],
                                        peer_ip=self.tb_params['ecvc-lan0-vlan-ip'], enable=True, role='primary',
                                        mclt=self.mclt_new,
                                        split=self.split_new, max_resp_delay=self.max_resp_delay_new,
                                        max_unack_updates=self.max_unack_updates_new,
                                        load_bal_max=self.load_bal_max_new, my_port=self.my_port_new,
                                        peer_port=self.peer_port_new)
        self.configureDhcpFailoverOnLan(nepk=self.ecvc_ne, interface='lan0', my_ip=self.tb_params['ecvc-lan0-vlan-ip'],
                                        peer_ip=self.tb_params['ecva-lan0-vlan-ip'], enable=True, role='secondary',
                                        mclt=self.mclt_new,
                                        split=self.split_new, max_resp_delay=self.max_resp_delay_new,
                                        max_unack_updates=self.max_unack_updates_new,
                                        load_bal_max=self.load_bal_max_new, my_port=self.my_port_new,
                                        peer_port=self.peer_port_new)
        pids_new = self.verifyDHCPServerProcessStarted()

        self.step.genStep("Verify DHCP process is restarted.")
        assert_not_equal(pids_orig, pids_new)

        self.step.genStep("Verify the configs are updated.")
        self.verifyConfigFile(self.spsessions[0], self.exp_config_primary)
        self.verifyConfigFile(self.spsessions[1], self.exp_config_secondary)
        self.verifyConfigSameWithApp()


        self.rebootAppliances()
        self.verifyConfigFile(self.spsessions[0], self.exp_config_primary)
        self.verifyConfigFile(self.spsessions[1], self.exp_config_secondary)
        self.verifyDHCPServerProcessStarted(self.process_interface)
        time.sleep(90)
        self.verifyConfigSameWithApp()

    def addVlanInterfaces(self):
        self.step.genStep("Add vlan interfaces to lan0.")
        self.spsessions[0].execute(("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s") % (
        self.tb_params['ecva-lan0-vlan-ip'], self.tb_params['ecva-lan0-vlan-id']))
        self.spsessions[1].execute(("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s") % (
        self.tb_params['ecvc-lan0-vlan-ip'], self.tb_params['ecvc-lan0-vlan-id']))

    def verifyConfigSameWithApp(self):
        self.step.genStep("Verify modification from orchestrator are the same with those on appliances.")
        config_ecva_gms = getGmsRestSession(GmsRestURL.DEPLOYMENT_NEPK % self.ecva_ne)
        config_ecvc_gms = getGmsRestSession(GmsRestURL.DEPLOYMENT_NEPK % self.ecvc_ne)
        config_ecva_app = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        config_ecvc_app = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        assert_equal(config_ecva_gms, config_ecva_app, "Configs are not the same: gms: %s, app: %s." % (config_ecva_gms, config_ecva_app))
        assert_equal(config_ecvc_gms, config_ecvc_app, "Configs are not the same: gms: %s, app: %s." % (config_ecvc_gms, config_ecvc_app))
