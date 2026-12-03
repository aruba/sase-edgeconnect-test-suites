import pytest
import lab_credentials
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from pexpect.pxssh import pxssh, ExceptionPxssh, TIMEOUT
from templates.vxoa.system_gms_virtual_deployments_temp import SystemGmsVirtualDeploymentsTemp
from retry import retry


pytestmark = [
    pytest.mark.system_gms_virtual_deployment_test,
    pytest.mark.test_07_redhat_9_gms_deployment
]
class Test_07_redhat_9_gms_deployment(SystemGmsVirtualDeploymentsTemp,TestCase):
    """
    : GMS Virtual Deployment on redhat 9.1.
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
        self.redhat = ["redhat"]
        self.redhat_info = createSpecificTgInfos(tgs_name=self.redhat, params_match_rule='full')
        self.redhat_sess = self.redhat_info[0]['tgsess']
        self.redhat_info_2 = createSpecificTgInfos(tgs_name=self.redhat, params_match_rule='full')
        self.hypervisor_session = self.redhat_info_2[0]['tgsess']
        self.gms_details['mgmt_addr'] = self.tb_params["REDHAT_9_KVM_IP_ADDR"]
        self.gms_details['gms_mac'] = self.tb_params["REDHAT_9_KVM_MAC_ADDR"]
        self.gms_address_1 = self.tb_params["REDHAT_9_KVM_IP_ADDR_1"]
        self.mac_address_1 = self.tb_params["REDHAT_9_KVM_MAC_ADDR_1"]
        self.session = requests.Session()
        self.tg_name = ['tg1-fc14']
        self.tg_info = createSpecificTgInfos(tgs_name=self.tg_name, params_match_rule='full')
        self.tg1_fc14_ip = self.tg_info[0]['mgmt_addr']
        self.tg1_fc14_username = self.tg_info[0]['login']
        self.tg1_fc14_password = self.tg_info[0]['password']
        ################################
        GmsTestGlobals.GMSHOST = GmsTestGlobals.getGMSHost()
        GmsTestGlobals.GMSHOST['mgmt_addr'] = self.gms_details['mgmt_addr']
        self.modify_gms_ip_on_json(mgmt_addr=self.gms_details['mgmt_addr'])
        # self.ver = os.environ['Upgrade_GMS_BRANCH']
        self.first_image_path = "/root/Downloads/{}/Orchestrator-{}.qcow2".format(self.gms_build,
                                                                                   self.gms_build.rsplit(".", 1)[0])
        self.second_image_path = "/root/Downloads/{}/{}/Orchestrator-{}.qcow2".format(self.gms_build,self.vm_name_1,
                                                                                    self.gms_build.rsplit(".", 1)[0])

    def test_07_redhat_9_gms_deployment(self):
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_details['mgmt_addr'],connection_expected = False)
        time.sleep(30)
        self.download_gms_image_make_copies(self.redhat_sess)
        self.step.genStep("test to create and verify gms on hypervisor %s" % self.redhat_info[0]['mgmt_addr'])
        self.create_gms_vm_on_kvm_hypervisor(self.redhat_sess,vm_name=self.vm_name, mac_address=self.gms_details['gms_mac'],
                                             image_path= self.first_image_path )
        time.sleep(150)     # wait for gms services to come up
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_details['mgmt_addr'])
        self.gms_admin_and_root_password_change(self.hypervisor_session)
        self.vm_sess = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
                                        password=self.gms_details['password'], os_name='rockylinuxos')

        if self.compare_gms_version(self.gms_build, "9.6.0"):
            self.wait_for_nginx_service_running(self.vm_sess)
        self.wait_for_gms_service_running(self.vm_sess)

        self.step.genStep("start verification suggested by Vaijayanthi ")
        ################################################################
        self.login_to_gms_ui_user_admin_passwd_admin_change_passwd()
        Sel().quit()
        ###############################################################

        self.tg_info1 = createSpecificTgInfos(tgs_name=self.tg_name, params_match_rule='full')
        self.tg_session = self.tg_info1[0]['tgsess']
        self.create_gms_back_up(self.tg_session)
        self.vm_sess2 = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
                                         password=self.gms_details['password'], os_name='rockylinuxos')
        self.gms_restore_with_gms_user(self.tg_session, self.vm_sess2)
        self.vm_sess3 = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
                                         password=self.gms_details['password'], os_name='rockylinuxos')
        self.gms_restore_with_root_user(self.tg_session, self.vm_sess3)
        ############################################################################

        self.vm_sess = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
                                        password=self.gms_details['password'], os_name='rockylinuxos')

        # Adding <redacted-ip> in resolve.conf for VM to use Google dns, this is required in qcow2 images deployment
        result = self.update_resolve_conf(self.vm_sess, os_name='rockylinuxos')
        self.step.genInfo(result)

        self.gms_portal_config_and_approve(self.vm_sess)

        sc_status = self.get_sc_service_details(self.vm_sess)
        assert_true("active (running)" in sc_status)

        data1 = self.verify_gms_users(self.vm_sess)
        assert_true(self.def_usr_gms in data1 and self.def_usr_admin in data1)

        data111 = self.verify_os(self.vm_sess)
        assert_true(data111, "Host OS verification failed")

        data112 = self.verify_python_version(self.vm_sess)
        assert_true(self.python_version in data112, "Python version verification failed")

        if self.compare_gms_version(self.gms_build, "9.6.0"):
            data2 = self.verify_syslog_proxy_open_ports(self.vm_sess, self.syslog_proxy_ports_9_6)
        else:
            data2 = self.verify_syslog_proxy_open_ports(self.vm_sess, self.syslog_proxy_ports)
        assert_true(len(data2) == 0, "Extra ports opened than expected {}".format(data2))

        if self.compare_gms_version(self.gms_build, "9.6.0"):
            data222 = self.verify_tcp_open_ports(self.vm_sess, self.tcp_ip_ports_9_6)
        else:
            data222 = self.verify_tcp_open_ports(self.vm_sess, self.tcp_ip_ports)
        assert_true(len(data222) == 0, "Extra ports opened than expected {}".format(data222))

        data3, data4 = self.verify_firewall(self.vm_sess)
        assert_true(self.firewall_state == data3[-1])
        assert_true(self.firewall_services == data4[-1])

        data5 = self.login_as_default_usr_pass(vm_ip=self.gms_details['mgmt_addr'], username='admin', password=lab_credentials.get('lab_password'))
        self.step.genInfo(self.default_usr_war in data5)

        time.sleep(10)
        self.vm_sess = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
                                        password=self.gms_details['password'], os_name='rockylinuxos')
        time.sleep(5)
        data6 = self.verify_swap_memory(self.vm_sess)
        if self.compare_gms_version(self.gms_build, "9.6.0"):
            assert_true(int(data6['swap']['total'][:-2]) == self.swap_mem_81, "Check for swap >= 81 GB")
        else:
            assert_true(int(data6['swap']['total'][:-2]) >= self.swap_mem_64, "Check for swap >= 64 GB")

        data7 = self.verify_uuid_from_mysql(self.vm_sess)
        assert_true(data7)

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
        if self.compare_gms_version(self.gms_build, "9.6.0"):
            assert_true(self.ulimit_1048576 in data15)
        else:
            assert_true(self.ulimit_65535 in data15)

        data16 = self.verify_openssl_version(self.vm_sess, os_name='rockylinuxos')
        assert_true(self.openssl_ver in data16)

        data17 = self.verify_fips_mode(self.vm_sess)
        assert_true(data17, "Fips mode verification failed")

        data18, data181, data182, data183 = self.verify_orch_setup_options(self.vm_sess, vm_platform="kvm")
        assert_true(self.operating_system_rocky_linux in data18)
        assert_true(self.operating_system_rocky_linux in data181)
        assert_true(self.operating_system_rocky_linux in data182)
        # assert_true(self.operating_system_rocky_linux in data183) # -m support is removed 9.6.0 onwards

        data19 = self.verify_update_packges(self.vm_sess)
        assert_true("Complete!" in data19)

        ####################################################################
        if self.compare_gms_version(self.gms_build, "9.4.0"):
            self.step.genStep("create second GMS for uuid and cer and key uniqness verification")
            self.create_second_GMS_for_verfiy_uniquness()
            self.second_gms_sess = self.login_to_VM(vm_ip=self.gms_address_1, username='admin',
                                                    password=self.gms_details['password'], os_name='rockylinuxos')
            if self.compare_gms_version(self.gms_build, "9.6.0"):
                self.wait_for_nginx_service_running(self.second_gms_sess)
            self.wait_for_gms_service_running(self.second_gms_sess)
            self.verfiy_uniquness(self.vm_sess, self.second_gms_sess)
        else:
            self.step.genWarning("GMS version is not 9.4.0, so skipping the test")

        # Upgrade test disabled as we are doing test on latest build only
        #####################################################################################
        # self.vm_sess1 = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
        #                                 password=self.gms_details['password'], os_name='rockylinuxos')
        # self.config_fips_mode(self.vm_sess1, mode='disable')
        # time.sleep(60)
        # self.vm_sess1 = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
        #                                 password=self.gms_details['password'], os_name='rockylinuxos')
        # self.upgrade_gms(self.vm_sess1)
        # gms_version = getGmsCurrentVersion()
        # self.step.genStep("GMS Version after Upgrade : %s" % gms_version)
        # assert_true(self.ver in gms_version,"gms version don't match")
        #####################################################################


    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.modify_gms_ip_on_json()
            self.remove_orchestrator_from_portal()
            self.logout_from_VM(self.vm_sess)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.remove_gms_vm_on_kvw_hypervisor(self.redhat_sess)
            self.redhat_sess.close()
            self.hypervisor_session.close()
            self.abortTraffic(only_source=True)
            self.traffic_src_sess.close()
            self.vm_sess.close()

    def download_gms_image_make_copies(self, hypervisor_sess):
        self.step.genStep("create dir and download the {} image".format(self.gms_build))
        hypervisor_sess.execute("cd /root/Downloads")
        self.step.genStep("create dir and download the {} image".format(self.gms_build))
        hypervisor_sess.execute("mkdir {}".format(self.gms_build))
        hypervisor_sess.execute("cd {}".format(self.gms_build))
        self.step.genInfo(("wget http://" + lab_credentials.get('ip_2170') + "/builds/orchestrator/{}/Orchestrator-{}.qcow2").format(
            self.gms_build, self.gms_build.rsplit(".", 1)[0]))
        hypervisor_sess.execute(
            ("wget http://" + lab_credentials.get('ip_2170') + "/builds/orchestrator/{}/Orchestrator-{}.qcow2").format(
                self.gms_build, self.gms_build.rsplit(".", 1)[0]))
        hypervisor_sess.execute("mkdir {}".format(self.vm_name_1))
        hypervisor_sess.execute("cd {}".format(self.vm_name_1))
        hypervisor_sess.execute("cp /root/Downloads/{}/Orchestrator-{}.qcow2 .".format(self.gms_build,
                                                                                       self.gms_build.rsplit(".", 1)[0]))

    def create_gms_vm_on_kvm_hypervisor(self, hypervisor_sess, vm_name=None, mac_address=None,image_path=None):
        try:
            self.step.genStep("create_vm_on_kvm_hypervisor")
            logger.info(hypervisor_sess.execute(
                "virt-install --name={} --import --noautoconsole --vcpus=2 --ram=4096 "
                "--disk path={},format=qcow2,bus=virtio,cache=none --network "
                "bridge=mgmt0,model=virtio --os-type=linux --os-variant=fedora26 -m={}".format(vm_name,
                   image_path, mac_address)))
            time.sleep(120)
            self.clear_buffer(hypervisor_sess)
            # virsh domiflist
            virsh_list = hypervisor_sess.execute("virsh list")
            logger.info(virsh_list)
            assert_true("GMS" in virsh_list and "running" in virsh_list)
            virsh_domiflist = hypervisor_sess.execute("virsh domiflist {}".format(vm_name))
            logger.info(virsh_domiflist)
            assert_true(mac_address in virsh_domiflist)
        except AssertionError as e:
            self.step.genWarning("Exception: %s" % e)
            raise


    def create_second_GMS_for_verfiy_uniquness(self):
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_address_1, connection_expected=False)
        time.sleep(30)
        self.create_gms_vm_on_kvm_hypervisor(self.redhat_sess, vm_name=self.vm_name_1,
                                                            mac_address=self.mac_address_1,image_path=self.second_image_path)
        time.sleep(120)
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_address_1)
        time.sleep(30)
        self.gms_admin_and_root_password_change(self.hypervisor_session, mgmt_addr=self.gms_address_1)

    @retry(Exception, delay=5, tries=2)
    def remove_gms_vm_on_kvw_hypervisor(self, hypervisor_sess):
        try:
            self.step.genStep("remove_vm_on_kvw_hypervisor")
            self.clear_buffer(hypervisor_sess)
            logger.info(hypervisor_sess.execute("virsh destroy %s" % self.vm_name))
            logger.info(hypervisor_sess.execute("virsh undefine %s" % self.vm_name))
            logger.info(hypervisor_sess.execute("virsh destroy %s" % self.vm_name_1))
            logger.info(hypervisor_sess.execute("virsh undefine %s" % self.vm_name_1))
            logger.info(hypervisor_sess.execute("rm -rf /root/Downloads/%s" % self.gms_build))
            self.clear_buffer(hypervisor_sess)
            self.step.genStep("verify clean up of vm on hypervisor")
            virsh_list = hypervisor_sess.execute("virsh list")
            logger.info(virsh_list)
            assert_false(self.vm_name in virsh_list)
        except Exception as error:
            logger.info(error)
            raise
