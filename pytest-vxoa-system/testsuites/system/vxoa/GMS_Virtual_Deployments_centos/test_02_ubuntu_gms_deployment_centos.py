import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from pexpect.pxssh import pxssh, ExceptionPxssh, TIMEOUT
from templates.vxoa.system_gms_virtual_deployments_temp import SystemGmsVirtualDeploymentsTemp
import lab_credentials


pytestmark = [
    pytest.mark.system_gms_virtual_deployment_test_centos,
    pytest.mark.test_02_ubuntu_gms_deployment_centos
]
class Test02UbuntuGMSDeplyoment(SystemGmsVirtualDeploymentsTemp, TestCase):
    """
    : GMS Virtual Deployment on Ubuntu.
    Description:Create GMS on KVM using virsh commands and verify and delete VM on Hypervisor.
    Supported Version: All
    author: jkumar

    Steps:
    1. Create VM on hypervisor with name GMS by downloading image from build server.
    2. Config portal and account deatils.
    3. Approve it on portal.
    4. send ping traffic from the TG to GMS and verfiy response.
    5. Verify the portal registered and gms service status to confirm proper working of image
    6. Remove GMS VM and Image on hypervisor.

    """

    def setUp(self):
        self.init()
        self.ubuntu = ["ubuntu"]
        self.ubuntu_info = createSpecificTgInfos(tgs_name=self.ubuntu, params_match_rule='full')
        self.ubuntu_sess = self.ubuntu_info[0]['tgsess']
        self.ubuntu_info_2 = createSpecificTgInfos(tgs_name=self.ubuntu, params_match_rule='full')
        self.hypervisor_session = self.ubuntu_info_2[0]['tgsess']
        self.gms_details['mgmt_addr'] = self.tb_params["UBUNTU_20_04_KVM_IP_ADDR"]
        self.gms_details['gms_mac'] = self.tb_params["UBUNTU_20_04_KVM_MAC_ADDR"]


    def test_02_ubuntu_gms_deployment(self):
        self.step.genStep("test to create and verify gms on hypervisor %s" % self.ubuntu_info[0]['mgmt_addr'])
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_details['mgmt_addr'], connection_expected=False)
        time.sleep(30)
        self.create_gms_vm_on_kvm_hypervisor(self.ubuntu_sess)
        time.sleep(60)
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_details['mgmt_addr'])
        time.sleep(30)
        self.gms_admin_and_root_password_change(self.hypervisor_session)

        self.step.genStep("start verification suggested by Vaijayanthi")
        self.vm_sess = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
                                        password=self.gms_details['password'])

        result = self.update_resolve_conf(self.vm_sess)
        self.step.genInfo(result)

        self.gms_portal_config_and_approve()

        data1 = self.verify_gms_users(self.vm_sess)
        assert_true(self.def_usr_gms in data1 and self.def_usr_admin in data1)

        data111 = self.verify_os(self.vm_sess)
        assert_true(self.operating_system in data111)

        data2 = self.verify_syslog_proxy_open_ports(self.vm_sess, self.syslog_proxy_ports)
        assert_true(len(data2) == 0, "Extra ports opened than expected {}".format(data2))

        data222 = self.verify_tcp_open_ports(self.vm_sess, self.tcp_ip_ports)
        assert_true(len(data222) == 0, "Extra ports opened than expected {}".format(data222))

        data3, data4 = self.verify_firewall(self.vm_sess)
        assert_true(self.firewall_state == data3)
        assert_true(self.firewall_services == data4)

        data5 = self.login_as_default_usr_pass(vm_ip=self.gms_details['mgmt_addr'], username='admin', password=lab_credentials.get('lab_password'))
        self.step.genInfo(self.default_usr_war in data5)

        data6 = self.verify_swap_memory(self.vm_sess)
        assert_true(int(data6['swap']['total'][:-1]) >= self.swap_mem, "Check for swap >= 64 GB")

        # data7 = self.verify_uuid_from_mysql(self.vm_sess)
        # assert_true(data7)

        data8 = self.verify_platforms(self.vm_sess)
        assert_true(data8 == self.kvm)

        data9, data10, data101 = self.verify_db_server_stop_start(self.vm_sess)
        assert_true([True for i in data101 if self.mysql_running_msg in i])
        assert_true([True for i in data9 if self.db_stopped_msg in i])
        assert_true([True for i in data10 if self.mysql_starting_msg in i])
        assert_true([True for i in data10 if self.mysql_started_msg in i])
        assert_true([True for i in data10 if self.db_started_msg in i])

        data11 = self.verify_dot_not_in_path_var(self.vm_sess)
        assert_true("." not in data11)

        data12 = self.verify_nslookup_output(self.vm_sess)
        assert_true(self.nslookup in data12)
        data13 = self.verify_dig_output(self.vm_sess)
        assert_true(self.dig in data13)
        data14 = self.verify_whois_output(self.vm_sess)
        assert_true(self.whois in data14)

        data15 = self.verify_ulimit_output(self.vm_sess)
        assert_true(self.ulimit in data15)

        data16 = self.verify_openssl_version(self.vm_sess)
        assert_true(self.openssl_ver in data16)

        data17 = self.verify_fips_mode(self.vm_sess)
        assert_true(self.fips_mode in data17)

        # data18, data181, data182, data183 = self.verify_orch_setup_options(self.vm_sess, vm_platform="kvm")
        # assert_true(self.operating_system_rocky_linux in data18)
        # assert_true(self.operating_system_rocky_linux in data181)
        # assert_true(self.operating_system_rocky_linux in data182)
        # assert_true(self.operating_system_rocky_linux in data183)

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            # self.deployed_gmssession.execute("/home/gms/scriptsForiTest/remove_orchestrators_on_portal.py %s" % self.portal_account_id)
            time.sleep(60)
            self.remove_orchestrator_from_portal()
            self.logout_from_VM(self.vm_sess)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.remove_gms_vm_on_kvw_hypervisor(self.ubuntu_sess)
            self.ubuntu_sess.close()
            self.hypervisor_session.close()
            self.abortTraffic(only_source=True)
            self.traffic_src_sess.close()