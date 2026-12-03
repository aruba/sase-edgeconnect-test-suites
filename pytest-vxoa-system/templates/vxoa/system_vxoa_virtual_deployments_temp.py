from api.common.apmgm_dependency import *
from pexpect.pxssh import pxssh, ExceptionPxssh
import session
import subprocess
import logging
from api.cli.configurationcli import *
import lab_credentials

logger = logging.getLogger(__name__)
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
from retry import retry


class SystemVxoaVirtualDeploymentsTemp(SystemVxoaTemp):
    """
    system_vxoa_virtual_deployments
    Author: jkumar
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.flow_ips = [self.tb_params["tg1-fc14-eth1"], self.tb_params["tgm-fc10-eth1"]]
        self.dst_tg = self.drive_data['dst_tg'][0]
        self.src_tg = self.drive_data['src_tg'][0]
        self.vxoa_build = os.environ['VXOA_BRANCH']
        self.step.genStep("Appliance version is: {}".format(self.vxoa_build))
        self.gms_host = GmsTestGlobals.getGMSHost()
        self.gmssession = session.Gms_Shell(self.gms_host)
        self.gmsrest = GmsRest()
        self.flow_count = 1
        self.flow_index = 0
        self.portal_url = self.drive_data['portal_url'][0]
        self.tb_account = self.drive_data['tb_account']
        self.gms_ip = self.gms_host['mgmt_addr']
        #self.mac_address = self.drive_data['mac_address'][0]
        self.network_bridge = self.drive_data['network_bridge'][0]
        #self.vxoa_ip = self.tb_params["VXOA_IP"]
        self.sps = [{'name': 'ecorg', 'id': 4126, 'mgmt_addr':"", 'login': 'admin', 'password': lab_credentials.get('lab_password'),
             'init_script': '', 'role': 'spcli'}]
        self.vxoa_details = {'login': 'admin', 'password': lab_credentials.get('lab_password')}
        self.portal = PortalRest()
        self.vm_name = "ECV"
        self.skip_errors_before = True
        self.skip_errors_after = True

    @retry(Exception, delay=30, tries=20)
    def config_portal_and_gms_details_on_appliance(self):
        try:
            self.step.genStep("config_portal_and_gms_details_on_appliance")
            self.sps[0]['name'] = "ecorg-" + genRandomChar('alphabet', 4)
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            self.spsessions[0].execute("hostname %s" % self.sps[0]['name'])
            self.spsessions[0].execute("wr mem")
            time.sleep(220)
            portal_init_data = {
                "primaryIp": self.portal_url,
                "primaryPort": 443,
                "helpEnabled": False
            }
            time.sleep(5)
            appliancePostBySp(RestURL.SPPORTAL_CONFIG, portal_init_data, self.sps[0])
            portal_data = {
                "account": self.tb_account[0],
                "group": "Unassigned",
                "site": "Unassigned",
                "accountKey": self.tb_account[1]
            }
            appliancePostBySp(RestURL.SPPORTAL_REGISTER, portal_data, self.sps[0])
            time.sleep(5)
            gms_data = {
                self.gms_ip: {
                    "self": self.gms_ip,
                    "ssl_enabled": False,
                    "keepalive_count": 0,
                    "port": 0
                }
            }
            appliancePostBySp(RestURL.GMS_REACHABILITY, gms_data, self.sps[0])
            time.sleep(30)
            self.spsessions[0].execute("wr mem")
            time.sleep(30)
        except AssertionError as error:
            logger.info(error)
            raise
        except Exception as error:
            logger.info(error)
            raise

    def removeAppliancesFromOrch(self):
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        if len(self.appliances) != 0:
            for appliance in self.appliances:
                if (self.sps[0]['name'] in appliance['hostName']):
                    self.nepks = appliance['id']
                    deleteGmsRestSession(GmsRestURL.APPLIANCE_DELETEFORDISCOVERY_ID % self.nepks)
                    time.sleep(20)
                    break
        time.sleep(60)
        discovered = getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED)
        deny_delete_list = []
        for vxoa in discovered:
            deny_delete_list.append(vxoa['portalObjectId'])
        self.step.genStep("Adding all denied Appliance for delete")
        denied = getGmsRestSession(GmsRestURL.APPLIANCE_DENIED)
        for vxoa in denied:
            deny_delete_list.append(vxoa['portalObjectId'])
        if len(deny_delete_list) != 0:
            deny_delete = {"DeniedAppliancePortalObjectId": deny_delete_list}
            postGmsRestSession(GmsRestURL.APPLIANCE_DENIED_DELETE, deny_delete)

    def decommision_appliance_on_portal_and_remove_on_gms(self):
        self.step.genStep("decommision_appliance_on_portal_and_remove_on_gms")
        self.portal.decommissionAll(self.tb_account[0])
        time.sleep(60)
        self.removeAppliancesFromOrch()
        # logger.info(self.gmssession.execute("/home/gms/scriptsForiTest/remove_appliances_on_gms.py"))
        time.sleep(30)

    def ping_vm_ip(self,src_tgs_name=None,src_tg_ip=None, vm_ip=None,connection_expected=True):

        self.ping_output_file = "ping_result.txt"
        if (src_tg_ip is None) or (vm_ip is None):
            self.step.genStep("Provide Source TG IP and application_ip ")
        else:
            tgs_name = [src_tgs_name]
            tgs = createSpecificTgInfos(tgs_name, 'full')
            self.traffic_src_sess = tgs[0]['tgsess']
            self.step.genInfo(
                "Send ping traffic, src: %s, dst: %s,connection_expected: %s." %
                (src_tg_ip, vm_ip, connection_expected))
            self.traffic_src_sess.execute(
                "nohup ping %s | while read endlooop; do echo \"$(date): $endlooop\"; done > %s &" % (
                vm_ip, self.ping_output_file))
            self.validate_ping_traffic(ping_src_sess=self.traffic_src_sess, connection_expected=connection_expected)

    def send_ping_traffic_verify(self, connection_expected=True, verfiy_flow_details=True):
        self.step.genStep("send_ping_traffic_verify from TG %s -> %s" % (self.src_tg, self.dst_tg))
        self.sendallTraffic(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], src=self.src_tg, dst=self.dst_tg)
        time.sleep(30)
        self.verify_ping(connection_expected, verfiy_flow_details)

    @retry(Exception, delay=10, tries=10)
    def verify_ping(self, connection_expected, verfiy_flow_details):
        try:
            expected_flow_details = [
                {'section': 'General',
                 'sub_section': 'Stats',
                 'flow_field': 'Source IP',
                 'value': self.flow_ips[0]},
                {'section': 'General',
                 'sub_section': 'Stats',
                 'flow_field': 'Dest IP',
                 'value': self.flow_ips[1]},
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'Protocol',
                 'value': "icmp"}
            ]

            if verfiy_flow_details:
                self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], port="0", sp=self.sps[0],
                                      multiple_details=True,
                                      expected_flow_details=expected_flow_details)

            self.validate_ping_traffic(connection_expected=connection_expected)
        except AssertionError as error:
            logger.info(error)
            raise
        except Exception as error:
            logger.info(error)
            raise

    @retry(Exception, delay=50, tries=60)
    def approve_appliace_and_verfiy_on_gms(self):
        self.step.genStep("Approve discovered VXOA with retries")
        try:
            discovered = getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED)

            sp_rest = [x for x in discovered if
                       x['applianceInfo']['reachabilityStatus'] == 1 and x['applianceInfo']['hostname'] == self.sps[0][
                           'name']]
            if sp_rest:

                group_id = sp_rest[0]['id']
                grp= {
                    "id": "1.Network",
                    "latitude": 0,
                    "longitude": 0
                }
                #postGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED_APPROVE_ID % sp_rest[0]['id'], {'id': group_id})
                postGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED_APPROVE_ID % sp_rest[0]['id'], grp) #new added
            else:
                raise AssertionError
            # verfiy that appliance has discovered
            out = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
            logger.info(out)
            assert_true(out, "Appliance not discovered on Orch")
        except AssertionError as error:
            logger.info(error)
            raise
        except UnboundLocalError as error:
            logger.info(error)
            raise

    def create_vm_on_kvm_hypervisor(self,hypervisor_sess,mac_address =None,vxoa=False):
        self.step.genStep("create_vm_on_kvm_hypervisor")
        hypervisor_sess.execute("cd /root/Downloads")
        response = hypervisor_sess.execute(("wget http://" + lab_credentials.get('ip_2170') + "/builds/latest/%s/ecv/qcow2/ECV-%s.qcow2") % (
            self.vxoa_build, self.vxoa_build))
        logger.info(response)
        ecv_creation = hypervisor_sess.execute(
            "virt-install --name=%s --import --noautoconsole --vcpus=2 --ram=4096 --disk path=/root/Downloads/ECV-%s.qcow2,format=qcow2,bus=virtio,cache=none --network bridge=%s,model=virtio --os-type=linux --os-variant=fedora26 -m=%s" % (
                self.vm_name, self.vxoa_build, self.network_bridge, mac_address))
        logger.info(ecv_creation)
        time.sleep(90)
        # virsh domiflist
        virsh_list = hypervisor_sess.execute("virsh list")
        logger.info(virsh_list)
        assert_true(self.vm_name in virsh_list and "running" in virsh_list)
        virsh_domiflist = hypervisor_sess.execute("virsh domiflist %s" % self.vm_name)
        logger.info(virsh_domiflist)
        assert_true(mac_address in virsh_domiflist)

    def remove_vm_on_kvw_hypervisor(self, hypervisor_sess):
        self.step.genStep("remove_vm_on_kvw_hypervisor")
        logger.info(hypervisor_sess.execute("virsh destroy %s" % self.vm_name))
        logger.info(hypervisor_sess.execute("virsh undefine %s" % self.vm_name))
        logger.info(hypervisor_sess.execute("rm -rf /root/Downloads/ECV-%s.qcow2*" % self.vxoa_build))
        time.sleep(30)
        self.step.genStep("verify clean up of vm on hypervisor")
        virsh_list = hypervisor_sess.execute("virsh list")
        logger.info(virsh_list)
        assert_false(self.vm_name in virsh_list)
