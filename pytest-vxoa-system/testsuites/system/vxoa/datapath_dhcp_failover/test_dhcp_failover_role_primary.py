import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_dhcp_failover,
    pytest.mark.datapath_dhcp_failover,
    pytest.mark.test_dhcp_failover_role_primary
]
class TestDhcpFailoverRolePrimary(SystemVxoaDhcpFailoverTemp, TestCase):
    """
    VXOA-52723: dhcpfo_06: Verification of appliance role when configured as "Primary Server"

    author: yizhang
    """

    def init(self):
        self.tg_names = ['tga']
        self.mclt = 60
        self.my_ip = self.tb_params['ecva-lan0-ip']
        self.peer_ip = self.tb_params['ecvc-lan0-ip']
        self.eth1_dhcp_ip = (lab_credentials.get('ip_1614'))
        self.backup_ip_range = list(range(21, 138))
        self.free_ip_range = list(range(139, 255))
        self.mac_address = self.drive_data['mac_address'][0]
        self.dhcp_server = self.tb_params['ecva-lan0-ip']
        self.exp_dhcp_exchange_msgs = [r'%s.*%s.*Connect xid: 0' % (self.my_ip, self.peer_ip),
                                       r'%s.*%s.*State xid: 0' % (self.peer_ip, self.my_ip),
                                       r'%s.*%s.*Update request all' % (self.my_ip, self.peer_ip),
                                       r'%s.*%s.*Binding update' % (self.peer_ip, self.my_ip),
                                       r'%s.*%s.*Binding acknowledge' % (self.my_ip, self.peer_ip),
                                       r'%s.*%s.*Update done' % (self.peer_ip, self.my_ip),
                                       r'%s.*%s.*State' % (self.my_ip, self.peer_ip),
                                       r'%s.*%s.*State' % (self.peer_ip, self.my_ip),
                                       r'%s.*%s.*Contact' % (self.my_ip, self.peer_ip),
                                       r'%s.*%s.*Contact' % (self.peer_ip, self.my_ip),
                                       r'%s.*%s.*DHCP Discover' % (('0.0.0.0'), ('255.255.255.255')),
                                       r'%s.*%s.*DHCP Offer' % (self.dhcp_server, ('255.255.255.255')),
                                       r'%s.*%s.*DHCP Request' % (('0.0.0.0'), ('255.255.255.255')),
                                       r'%s.*%s.*DHCP ACK' % (self.dhcp_server, ('255.255.255.255')),
                                       r'%s.*%s.*Binding update' % (self.my_ip, self.peer_ip),
                                       r'%s.*%s.*Binding acknowledge' % (self.peer_ip, self.my_ip)]

    def test_dhcp_failover_role_primary(self):
        self.setupTcpdump()
        self.configureDhcpFailoverOnLan(nepk=self.ecva_ne, interface='lan0', my_ip=self.my_ip,
                                        peer_ip=self.peer_ip, role='primary', enable=True, mclt=self.mclt)
        self.configureDhcpFailoverOnLan(nepk=self.ecvc_ne, interface='lan0', my_ip=self.peer_ip,
                                        peer_ip=self.my_ip, role='secondary', enable=True)
        self.verifyBothAppliancesNormal()
        self.acquireIPAddressFromTg()
        self.killTcpdump()
        self.analyzePcapMessages()
        self.verifyFullLeaseSent()
        self.verifyLeasesStatus()

    def restore(self):
        self.releaseIPAddressFromTg()