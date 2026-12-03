import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_dhcp_failover,
    pytest.mark.datapath_dhcp_failover,
    pytest.mark.test_dhcp_failover_messages_exchange_on_default_port_and_non_default_port
]
class TestDhcpFailoverMessagesExchangeOnDefaultPortAndNonDefaultPort(SystemVxoaDhcpFailoverTemp, TestCase):
    """
    VXOA-53640: dhcpfo_08: Validating of DHCP messages exchanges with the Peer on default port (647) and on non-default port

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
        self.port_non_default = '1647'
        self.decode_pcap_parameters = '-d tcp.port==1647,dhcpfo'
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
                                       r'%s.*%s.*Connect xid: 0' % (self.my_ip, self.peer_ip),
                                       r'%s.*%s.*State xid: 0' % (self.peer_ip, self.my_ip),
                                       r'%s.*%s.*Update request all' % (self.my_ip, self.peer_ip),
                                       r'%s.*%s.*Binding update' % (self.peer_ip, self.my_ip),
                                       r'%s.*%s.*Binding acknowledge' % (self.my_ip, self.peer_ip),
                                       r'%s.*%s.*Update done' % (self.peer_ip, self.my_ip),
                                       r'%s.*%s.*State' % (self.my_ip, self.peer_ip),
                                       r'%s.*%s.*State' % (self.peer_ip, self.my_ip),
                                       r'%s.*%s.*Contact' % (self.my_ip, self.peer_ip),
                                       r'%s.*%s.*Contact' % (self.peer_ip, self.my_ip)]

    def forceLoggingFilesRotation(self):
        self.spsessions[0].execute("logging files rotation force")

    def test_dhcp_failover_messages_exchange_on_default_port_and_non_default_port(self):
        self.setupTcpdump()
        self.configureDhcpFailoverOnLan(nepk=self.ecva_ne, interface='lan0', my_ip=self.my_ip,
                                        peer_ip=self.peer_ip, role='primary', enable=True, mclt=self.mclt)
        self.configureDhcpFailoverOnLan(nepk=self.ecvc_ne, interface='lan0', my_ip=self.peer_ip,
                                        peer_ip=self.my_ip, role='secondary', enable=True)
        self.verifyBothAppliancesNormal()

        self.forceLoggingFilesRotation()
        self.step.genStep("Modify the default port to a different port number (1647).")
        self.configureDhcpFailoverOnLan(nepk=self.ecva_ne, interface='lan0', my_ip=self.my_ip,
                                        peer_ip=self.peer_ip, role='primary', enable=True, mclt=self.mclt,
                                        my_port=self.port_non_default, peer_port=self.port_non_default)
        self.configureDhcpFailoverOnLan(nepk=self.ecvc_ne, interface='lan0', my_ip=self.peer_ip,
                                        peer_ip=self.my_ip, role='secondary', enable=True,
                                        my_port=self.port_non_default, peer_port=self.port_non_default)
        self.verifyBothAppliancesNormal()

        self.step.genInfo("Sleep 30 seconds.")
        time.sleep(30)
        self.killTcpdump()
        self.analyzePcapMessages()