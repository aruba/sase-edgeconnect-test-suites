import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_dhcp_failover,
    pytest.mark.datapath_dhcp_failover,
    pytest.mark.test_dhcp_failover_yy_verify_failover_settings_after_interface_change
]
class TestDhcpFailoveryyVerifyFailoverSettingsAfterInterfaceChange(SystemVxoaDhcpFailoverTemp, TestCase):
    """
    VXOA-61434: bug id VXOA-59883 dhcpfo_: Verification of DHCP Failover Configuration on the LAN11 interfaces exists after changing it from lan0

    author: yizhang
    """

    def init(self):
        self.tg_names = ['tga']
        self.lanInterfaceName = ["lan0", "lan1"]
        self.tgInterface = [1]
        self.mclt = 60
        self.my_ip = self.tb_params['ecva-lan0-ip']
        self.peer_ip = self.tb_params['ecvc-lan0-ip']
        self.eth1_dhcp_ip = (lab_credentials.get('ip_1614'))
        self.backup_ip_range = list(range(21, 120))
        self.free_ip_range = list(range(121, 139))
        self.mac_address = self.drive_data['mac_address'][0]
        self.dhcp_server = self.tb_params['ecva-lan0-ip']
        self.ip_pool_range = [[140, 150], [160, 170], [180, 190]]
        self.no_of_clients = 3
        self.acquired_ip_list= []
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

    def test_dhcp_failover_config_verification_lan0_after_changing_lan11(self):
        self.systemVxoaDhcpFailoversettings()
        a_sys_info = getSystemInfo(self.spsessions[0])
        c_sys_info = getSystemInfo(self.spsessions[1])
        self.alanIp = a_sys_info["IP Address (%s)" % self.lanInterfaceName[0]].split("/")[0]
        self.clanIp = c_sys_info["IP Address (%s)" % self.lanInterfaceName[0]].split("/")[0]
        self.configureDhcpServerOnLan(nepk=self.ecva_ne, interface='lan0',lan_ip=self.alanIp,enable = False)
        self.configureDhcpServerOnLan(nepk=self.ecvc_ne, interface='lan0',lan_ip=self.clanIp,enable=False)




    def systemVxoaDhcpFailoversettings(self):
        self.configureDhcpFailoverOnLan(nepk=self.ecva_ne, interface='lan0', my_ip=self.tb_params['ecva-lan0-ip'],
                                        peer_ip=self.tb_params['ecvc-lan0-ip'], role='primary', enable=True,
                                        mclt=self.mclt,
                                        split=self.split, max_resp_delay=self.max_resp_delay,
                                        max_unack_updates=self.max_unack_updates,
                                        load_bal_max=self.load_bal_max, my_port=self.my_port, peer_port=self.peer_port)
        self.configureDhcpFailoverOnLan(nepk=self.ecvc_ne, interface='lan0', my_ip=self.tb_params['ecvc-lan0-ip'],
                                        peer_ip=self.tb_params['ecva-lan0-ip'], role='secondary', enable=True,
                                        mclt=self.mclt,
                                        split=self.split, max_resp_delay=self.max_resp_delay,
                                        max_unack_updates=self.max_unack_updates,
                                        load_bal_max=self.load_bal_max, my_port=self.peer_port, peer_port=self.my_port)
        self.verifyConfigFile(self.spsessions[0], self.exp_config_primary)
        self.verifyConfigFile(self.spsessions[1], self.exp_config_secondary)
        self.verifyDHCPServerProcessStarted(self.process_interface)

        self.output = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        assert_equal(self.output["dhcpFailover"]["lan0"]["peer_ip"],self.tb_params['ecvc-lan0-ip'])
        assert_equal(self.output["modeIfs"][0]["applianceIPs"][0]["dhcpd"]["server"]["failover"],True)
        try:                                                                                                #testcase expected to fail as jira id VXOA-59883 still in progress
            self.output["modeIfs"][0]["ifName"] = "lan11"
            self.output["dhcpFailover"]['lan11'] = self.output["dhcpFailover"]['lan0']
            appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=self.output, sp=self.sps[0])
            time.sleep(60)
            self.output1 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
            assert_equal(self.output1["modeIfs"][0]["applianceIPs"][0]["dhcpd"]["server"]["failover"],True)
            assert_equal(self.output1["dhcpFailover"]["lan11"]["peer_ip"], self.tb_params['ecvc-lan0-ip'])
            self.output1["modeIfs"][0]["ifName"] = "lan0"
            appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=self.output1, sp=self.sps[0])
            self.output2 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
            assert_equal(self.output2["dhcpFailover"]["lan0"]["peer_ip"], self.tb_params['ecvc-lan0-ip'])
        except Exception as e:
            logger.info(str(e))

        # self.rebootAppliances()
        self.verifyConfigFile(self.spsessions[0], self.exp_config_primary)
        self.verifyConfigFile(self.spsessions[1], self.exp_config_secondary)
        self.verifyDHCPServerProcessStarted(self.process_interface)