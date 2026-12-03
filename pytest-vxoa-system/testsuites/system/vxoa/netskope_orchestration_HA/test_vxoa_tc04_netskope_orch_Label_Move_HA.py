import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_netskope_orch_HA,
    pytest.mark.test_vxoa_tc04_netskope_orch_Label_Move_HA
]
class test_tc12_netskope_orch_Label_Move_HA(SystemNetskopeOrchTemp, TestCase):
    """
    Netskope orchestration ping IPSLA verification with HA
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Netskope Orchestration
    Supported version: 9.3.x.x +
    """
    def test_vxoa_tc04_netskope_orch_Label_Move_HA(self):
        self.get_discovered_netskope_ips(appliances=self.HA_apps, expected=True)
        self.n_primary_labels = ['INET1']
        self.n_secondary_labels = ['INET2']
        self.n_backup_labels = ['LTE']
        self.configure_netskope(primary_labels=self.n_primary_labels,
                                secondary_labels=self.n_secondary_labels,
                                backup_labels=self.n_backup_labels)
        AuditLog = self.get_audit_log(duration=10)
        self.verify_interface_label_move_auditlog(AuditLog)
        for label in self.n_primary_labels:
            tunnel = "ThirdParty_Netskope_" + label + "_Primary_N1"
            flag1 = self.check_passthrough_tunnel_state(sps=[self.sps[0]], tunnel=tunnel, expected_admin_status='up', expected_oper_status='Up - Active')
            tunnel = "ThirdParty_Netskope_" + label + "_Primary_N2"
            flag2 = self.check_passthrough_tunnel_state(sps=[self.sps[0]], tunnel=tunnel, expected_admin_status='up', expected_oper_status='Up - Active')
        for label in self.n_secondary_labels:
            tunnel = "ThirdParty_Netskope_" + label + "_Secondary_N1"
            flag1 = self.check_passthrough_tunnel_state(sps=[self.sps[0]], tunnel=tunnel,
                                                        expected_admin_status='up',
                                                        expected_oper_status='Up - Active')
            tunnel = "ThirdParty_Netskope_" + label + "_Secondary_N2"
            flag2 = self.check_passthrough_tunnel_state(sps=[self.sps[0]], tunnel=tunnel,
                                                        expected_admin_status='up',
                                                        expected_oper_status='Up - Active')

        for label in self.n_backup_labels:
            tunnel = "ThirdParty_Netskope_" + label + "_Backup_N1"
            flag1 = self.check_passthrough_tunnel_state(sps=[self.sps[0]], tunnel=tunnel, expected_admin_status='up', expected_oper_status='Up - Active')
            tunnel = "ThirdParty_Netskope_" + label + "_Backup_N2"
            flag2 = self.check_passthrough_tunnel_state(sps=[self.sps[0]], tunnel=tunnel, expected_admin_status='up', expected_oper_status='Up - Active')
