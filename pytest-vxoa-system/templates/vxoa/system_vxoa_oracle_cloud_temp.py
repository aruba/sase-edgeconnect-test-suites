import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import os
import oci
import requests
import time
import sys
import New_appliancehelper
import re
import logging

class SystemVxoaOracleCloud(FlowsHelpers):
    """
    oracle cloud temp file
    author: gboga
    """

    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.oci_config_file_path = os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/config"
        self.key_file_path = os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/" + self.drive_data['key_file'][0]
        self.user = self.drive_data['user'][0]  #  User OCID
        self.fingerprint = self.drive_data['fingerprint'][0] # API Key Fingerprint
        self.tenancy = self.drive_data['tenancy'][0]  # Tenancy OCID
        self.image_ocid = self.drive_data['image_ocid'][0]  # Image OCID
        self.compartment_id = self.drive_data['compartment_id'][0] # Compartment OCID
        self.vnic_name = self.drive_data['vnic_name'][0] # VNIC Name
        self.vcn_cidr = self.drive_data['vcn_cidr'][0]  # VCN CIDR
        self.primary_vnic_private_ip = self.drive_data['primary_vnic_private_ip'][0] # primary_vnic_private_ip
        self.subnet_name = self.drive_data['subnet_name'][0] # Subnet Name
        self.subnet_cidr = self.drive_data['subnet_cidr'][0] # Subnet CIDR
        self.image_name = self.drive_data['image_name'][0] # Image Name
        self.instance_name = self.drive_data['instance_name'][0] # Instance Name
        self.internet_gateway_name = self.drive_data['internet_gateway_name'][0] # Internet Gateway Name
        self.security_list_name = self.drive_data['security_list_name'][0] # Security List Name
        self.route_table_name = self.drive_data['route_table_name'][0] # Route Table Name
        self.instance_shape = self.drive_data['instance_shape'][0] # instance Shape
        # self.object_storage_url = self.drive_data['object_storage_url'][0] # Source URL
        self.operating_system = self.drive_data['operating_system'][0] # Operating System
        self.operating_system_version = self.drive_data['operating_system_version'][0]  # Operating System Version
        self.ssh_private_key = os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/" + self.drive_data['ssh_private_key'][0]  # SSH Private Key to login to ecv
        self.ssh_public_key = self.drive_data['ssh_public_key'][0]  # SSH Public Key
        self.default_user = self.drive_data['default_user'][0]
        self.new_password = self.drive_data['new_password'][0]  # New Password
        self.host_name = "sqa" + genRandomChar("alphabet", 8)
        self.vcn_id = None
        self.subnet_id = None
        self.security_list_id = None
        self.instance_id = None
        self.internet_gateway_id = None
        self.default_route_table_id = None
        self.nepk = None
        self.serial = None
        self.testbed_params = unittest_globals.UnitTestGlobals.getTestbed().testbed['parameters']
        self.portal_host = self.testbed_params['PORTAL_HOST']
        self.portal_account_name = self.testbed_params['PORTAL_ACCOUNT']
        self.portal_account_key = self.testbed_params['PORTAL_ACCOUNT_KEY']
        self.gms_ip = GmsTestGlobals.getGMSHost()['mgmt_addr']
        self.gmsrest = GmsRest()
        self.portal = PortalRest()
        self.init()
        self.config_data = {
            "user": self.user,
            "fingerprint": self.fingerprint,
            "tenancy": self.tenancy,
            "region": self.region,
            "key_file": self.key_file_path  # Path to API Key
        }
        # Use the custom SSL context in OCI client
        self.compute_client = oci.core.ComputeClient(self.config_data)
        self.network_client = oci.core.VirtualNetworkClient(self.config_data)

    # def import_ecv_image(self):
    #     try:
    #         # Define Image Import Details
    #         image_details = oci.core.models.CreateImageDetails(
    #             compartment_id=self.compartment_id,
    #             display_name=self.image_name,
    #             image_source_details=oci.core.models.ImageSourceViaObjectStorageUriDetails(
    #                 source_type="objectStorageUri",
    #                 source_uri=self.object_storage_url,
    #                 operating_system=self.operating_system,
    #                 operating_system_version=self.operating_system_version
    #             )
    #         )
    #         response = self.compute_client.create_image(image_details)
    #         self.image_ocid = response.data.id
    #         self.step.genInfo("Imported EC-V Image id: %s" % self.image_ocid)
    #         self.step.genInfo("Waiting for Image to become available...")
    #         # Wait for the import to complete default is 2000 seconds max_wait_seconds=600
    #         oci.wait_until(self.compute_client, self.compute_client.get_image(self.image_ocid), 'lifecycle_state', 'AVAILABLE')
    #         self.step.genInfo("Image Imported Successfully: %s " % self.image_ocid)
    #     except oci.exceptions.ServiceError as e:
    #         self.step.genInfo("Error importing image: %s" % e.message)
    #         assert_false(True, "Failed to import image")
    #     return self.image_ocid

    # Function to Create VCN
    def create_vcn(self):
        try:
            vcn_details = oci.core.models.CreateVcnDetails(
                compartment_id=self.compartment_id,
                cidr_block=self.vcn_cidr,
                display_name=self.vnic_name,
                dns_label=self.vnic_name.lower()
            )
            vcn_response = self.network_client.create_vcn(vcn_details)
            vcn = vcn_response.data
            self.step.genInfo("VCN Created: vcn id: %s vcn.cidr: %s" % (vcn.id, vcn.cidr_block))
        except oci.exceptions.ServiceError as e:
            self.step.genInfo("Error in VCN Creation: %s" % e.message)
            assert_false(True, "Failed to create vcn")

        return vcn.id

    def create_internet_gateway(self, vcn_id):
        try:
            ig_details = oci.core.models.CreateInternetGatewayDetails(
                compartment_id=self.compartment_id,
                display_name=self.internet_gateway_name,
                is_enabled=True,
                vcn_id=vcn_id
            )
            ig_response = self.network_client.create_internet_gateway(ig_details)
            ig = ig_response.data
            self.step.genInfo("Internet Gateway Created: ig id: %s" % ig.id)
        except oci.exceptions.ServiceError as e:
            self.step.genInfo("Error in Internet Gateway Creation: %s" % e.message)
            assert_false(True, "Failed to create internet gateway")
        return ig.id

    def get_route_table_id(self, vcn_id, rt_name=None):
        try:
            route_tables = self.network_client.list_route_tables(self.compartment_id, vcn_id=vcn_id).data
            rt = next((rt for rt in route_tables if rt.display_name == rt_name), None)
            if rt:
                return rt.id
        except oci.exceptions.ServiceError as e:
            self.step.genInfo("Error in get_route_table_id: %s" % e.message)
            assert_false(True, "Failed to get_route_table_id")
        return None

    def update_route_table(self, rt_id, ig_id):
        try:
            route_table = self.network_client.get_route_table(rt_id).data
            # 4️⃣ Add Route Rule to Route Table
            new_route_rule = oci.core.models.RouteRule(
                destination=("0.0.0.0/0"),  # Allow all outbound traffic
                destination_type="CIDR_BLOCK",
                network_entity_id=ig_id
            )
            # Merge new rule with existing rules
            updated_route_rules = route_table.route_rules + [new_route_rule]

            update_route_table_details = oci.core.models.UpdateRouteTableDetails(
                route_rules=updated_route_rules
            )

            self.network_client.update_route_table(rt_id, update_route_table_details)
            self.step.genInfo("Updated Route Table to allow Internet Access %s" % rt_id)

        except oci.exceptions.ServiceError as e:
            self.step.genInfo("Error in update_route_table: %s" % e.message)
            assert_false(True, "Failed to update_route_table")

    # Function to Create Subnet
    def create_subnet(self, vcn_id):
        try:
            subnet_details = oci.core.models.CreateSubnetDetails(
                compartment_id=self.compartment_id,
                vcn_id=vcn_id,
                cidr_block=self.subnet_cidr,
                display_name=self.subnet_name,
                dns_label=self.subnet_name.lower()
            )
            subnet_response = self.network_client.create_subnet(subnet_details)
            subnet = subnet_response.data
            self.step.genInfo("Subnet Created: subnet id: %s subnet.cidr: %s" % (subnet.id, subnet.cidr_block))
        except oci.exceptions.ServiceError as e:
            self.step.genInfo("Error in subnet Creation: %s" % e.message)
            assert_false(True, "Failed to create subnet")
        return subnet.id

    def get_security_list_id(self, vcn_id, security_list_name=None):

        try:
            security_lists = self.network_client.list_security_lists(compartment_id=self.compartment_id, vcn_id=vcn_id).data
            for sec_list in security_lists:
                if sec_list.display_name == security_list_name:
                    self.step.genInfo("security_list_id : %s " % sec_list.id)
                    break
        except oci.exceptions.ServiceError as e:
            self.step.genInfo("Error in get_security_list_id: %s" % e.message)
            assert_false(True, "Failed to get_security_list_id")

        return sec_list.id

    def update_security_list(self, security_list_id=None):
        try:
            security_list_rules = self.network_client.get_security_list(security_list_id).data
            new_ingress_rule = [
                oci.core.models.IngressSecurityRule(  # Allow HTTP (Port 80)
                    protocol="6",
                    source=("0.0.0.0/0"),
                    tcp_options=oci.core.models.TcpOptions(
                        destination_port_range=oci.core.models.PortRange(min=80, max=80)
                    )
                ),
                oci.core.models.IngressSecurityRule(  # Allow HTTPS (Port 443)
                    protocol="6",
                    source=("0.0.0.0/0"),
                    tcp_options=oci.core.models.TcpOptions(
                        destination_port_range=oci.core.models.PortRange(min=443, max=443)
                    )
                )
            ]

            # Update security list with new rules
            update_security_list_details = oci.core.models.UpdateSecurityListDetails(
                ingress_security_rules=security_list_rules.ingress_security_rules + new_ingress_rule
            )

            # Apply update
            updated_security_list = self.network_client.update_security_list(
                security_list_id,
                update_security_list_details
            )

        except oci.exceptions.ServiceError as e:
            self.step.genInfo("Error in security list update: %s" % e.message)
            assert_false(True, "Failed to update security list")

    # Function to Create Security List
    def create_security_list(self, vcn_id):
        try:
            self.default_security_list_name = "Default Security List for " + self.vnic_name
            security_list_details = oci.core.models.CreateSecurityListDetails(
                compartment_id=self.compartment_id,
                vcn_id=vcn_id,
                display_name=self.default_security_list_name,
                ingress_security_rules=[
                    oci.core.models.IngressSecurityRule(  # Allow SSH (Port 22)
                        protocol="6",
                        source=("0.0.0.0/0"),
                        tcp_options=oci.core.models.TcpOptions(
                            destination_port_range=oci.core.models.PortRange(min=22, max=22)
                        )
                    ),
                    oci.core.models.IngressSecurityRule(  # Allow HTTP (Port 80)
                        protocol="6",
                        source=("0.0.0.0/0"),
                        tcp_options=oci.core.models.TcpOptions(
                            destination_port_range=oci.core.models.PortRange(min=80, max=80)
                        )
                    ),
                    oci.core.models.IngressSecurityRule(  # Allow HTTPS (Port 443)
                        protocol="6",
                        source=("0.0.0.0/0"),
                        tcp_options=oci.core.models.TcpOptions(
                            destination_port_range=oci.core.models.PortRange(min=443, max=443)
                        )
                    )
                ],
                egress_security_rules=[
                    oci.core.models.EgressSecurityRule(  # Allow all outbound traffic
                        protocol="all",
                        destination=("0.0.0.0/0")
                    )
                ]
            )
            security_list_response = self.network_client.create_security_list(security_list_details)
            security_list = security_list_response.data
            self.step.genInfo("Security List Created: security_list_id: %s" % security_list.id)
        except oci.exceptions.ServiceError as e:
            self.step.genInfo("Error in security list creation: %s" % e.message)
            assert_false(True, "Failed to create security list")

        return security_list.id

    # Function to create EC-V instance
    def create_ecv_instance(self, image_id):
        try:
            instance_details = oci.core.models.LaunchInstanceDetails(
                availability_domain=self.availability_domain,
                compartment_id=self.compartment_id,
                display_name=self.instance_name,
                shape=self.instance_shape,
                create_vnic_details=oci.core.models.CreateVnicDetails(
                    subnet_id=self.subnet_id,
                    assign_public_ip=True
                    # private_ip=self.primary_vnic_private_ip
                ),
                source_details=oci.core.models.InstanceSourceViaImageDetails(
                    image_id=image_id,
                    source_type="image"
                ),
                metadata={
                    "ssh_authorized_keys": self.ssh_public_key
                    # "account_name": self.portal_account_name,
                    # "account_key": self.portal_account_key
                },
            )
            instance = self.compute_client.launch_instance(instance_details).data
            self.step.genInfo("Instance Created: instance_id: %s" % instance.id)
            # Step 5: Wait for Instance to be in Running State
            self.step.genInfo("Waiting for instance to become active...")
            oci.wait_until(self.compute_client, self.compute_client.get_instance(instance.id), 'lifecycle_state', 'RUNNING')
            self.step.genInfo("Instance is now running.")
        except oci.exceptions.ServiceError as e:
            self.step.genInfo("Error in instance creation: %s" % e.message)
            assert_false(True, "Failed to create instance")

        return instance.id

    # Function to Delete the Custom Image
    # def delete_image(self, image_id):
    #     self.step.genInfo("Deleting Custom Image: %s" % image_id)
    #     try:
    #         self.compute_client.delete_image(image_id=image_id)
    #         self.step.genInfo("Image: %s deleted successfully." % image_id)
    #     except oci.exceptions.ServiceError as e:
    #         self.step.genInfo("Error deleting image: %s" % e.message)
    #         assert_false(True, "Failed to delete image")

    # Function to Terminate EC-V Instance
    def delete_instance(self, instance_id):
        self.step.genInfo("Terminating EC-V Instance: %s" % instance_id)
        try:
            self.compute_client.terminate_instance(instance_id)
            oci.wait_until(
                self.compute_client,
                self.compute_client.get_instance(instance_id),
                'lifecycle_state',
                'TERMINATED',
                max_wait_seconds=600
            )
            self.step.genInfo("Instance terminated successfully.")
        except oci.exceptions.ServiceError as e:
            self.step.genWarning("Error terminating instance: %s" % e.message)
            assert_false(True, "Failed to terminate instance")

    def delete_security_list(self, sec_list_id):
        try:
            self.step.genInfo("Deleting security list id: %s" % sec_list_id)
            self.network_client.delete_security_list(sec_list_id)
            self.step.genInfo("Deleted security list id: %s" % sec_list_id)
        except oci.exceptions.ServiceError as e:
            self.step.genInfo("Error removing security list: %s" % e.message)
            assert_false(True, "Failed to delete security list")

    def delete_route_table(self, rt_id):
        try:
            self.step.genInfo("Deleting route table id: %s" % rt_id)
            self.network_client.delete_route_table(rt_id)
            self.step.genInfo("Deleted route table id: %s" % rt_id)
        except oci.exceptions.ServiceError as e:
            self.step.genInfo("Error removing route table: %s" % e.message)
            assert_false(True, "Failed to delete route table")

    def delete_internet_gateway(self, ig_id):
        try:
            self.step.genInfo("Deleting internet gateway id: %s" % ig_id)
            self.network_client.delete_internet_gateway(ig_id)
            self.step.genInfo("Deleted internet gateway id: %s" % ig_id)
        except oci.exceptions.ServiceError as e:
            self.step.genInfo("Error removing internet gateway: %s" % e.message)
            assert_false(True, "Failed to delete internet gateway")

    def delete_subnet(self, subnet_id):
        try:
            self.step.genInfo("Deleting subnet id: %s" % subnet_id)
            self.network_client.delete_subnet(subnet_id)
            self.step.genInfo("Deleted subnet id: %s" % subnet_id)
        except oci.exceptions.ServiceError as e:
            self.step.genInfo("Error removing subnet: %s" % e.message)
            assert_false(True, "Failed to delete subnet")

    def delete_vcn(self, vcn_id):
        try:
            self.step.genInfo("Deleting vcn id: %s" % vcn_id)
            self.network_client.delete_vcn(vcn_id)
            self.step.genInfo("vcn id: %s deleted successfully." % vcn_id)
        except oci.exceptions.ServiceError as e:
            self.step.genInfo("Error removing vcn: %s" % e.message)
            assert_false(True, "Failed to delete vcn")

    def remove_route_table_rules(self, rt_id):
        try:
            route_table = self.network_client.get_route_table(rt_id).data
            current_rules = route_table.route_rules
            if not current_rules:
                self.step.genInfo("No rules to remove. Route Table is already empty.")
                return
            update_route_table_details = oci.core.models.UpdateRouteTableDetails(route_rules=[])
            self.network_client.update_route_table(rt_id, update_route_table_details)
            self.step.genInfo("Route Table Rules removed successfully for route table id: %s" % rt_id)
        except oci.exceptions.ServiceError as e:
            self.step.genInfo("Error in remove route table: %s" % e.message)
            assert_false(True, "Failed to remove route table")
    def getInstanceVnicDetails(self, instance_id):
        vnic_attachments = self.compute_client.list_vnic_attachments(self.compartment_id, instance_id=instance_id).data
        for vnic_attachment in vnic_attachments:
            vnic = self.network_client.get_vnic(vnic_attachment.vnic_id).data

        return vnic

    def resetpassword(self, spssession, user, new_password=None):

        self.step.genInfo("Resetting the password for the user: %s with password: %s" % (user, new_password))
        spssession.execute("username %s password %s" % (user, new_password))

    def config_portal_and_gms_details_on_appliance(self, spssession, sp):
        try:
            self.step.genStep("config_portal_and_gms_details_on_appliance")

            portal_init_data = {
                "primaryIp": self.portal_host,
                "primaryPort": 443,
                "helpEnabled": False
            }
            appliancePostBySp(RestURL.SPPORTAL_CONFIG, portal_init_data, sp)
            time.sleep(5)
            portal_data = {
                "account": self.portal_account_name,
                "group": "Unassigned",
                "site": "Unassigned",
                "accountKey": self.portal_account_key
            }
            appliancePostBySp(RestURL.SPPORTAL_REGISTER, portal_data, sp)
            time.sleep(5)
            gms_data = {
                self.gms_ip: {
                    "self": self.gms_ip,
                    "ssl_enabled": False,
                    "keepalive_count": 1,
                    "port":443
                }
            }
            appliancePostBySp(RestURL.GMS_REACHABILITY, gms_data, sp)
            time.sleep(30)
            spssession.execute("wr mem")
            time.sleep(30)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
            raise

    def approve_appliace_and_verfiy_on_gms(self, sp):
        self.step.genStep("Approve discovered VXOA with retries")
        try:
            self.group_id = '1.Network'
            gms_json = {
                self.gms_ip: {
                    "self": self.gms_ip,
                    "ssl_enabled": True,
                    "keepalive_count": 1,
                    "port": 443
                }
            }
            for i in range(10):
                time.sleep(35)
                discovered = getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED)
                get_apps = [x for x in discovered if x['applianceInfo']['reachabilityStatus'] == 1 and x['applianceInfo']['hostname'] == sp['name']]
                if not get_apps:
                    discovered = getGmsRestSession(GmsRestURL.APPLIANCE_DENIED)
                    get_apps = [x for x in discovered if x['applianceInfo']['reachabilityStatus'] == 1 and x['applianceInfo']['hostname'] == sp['name']]
                    if get_apps:
                        postGmsRestSession(GmsRestURL.APPLIANCE_REDISCOVERED_ID % get_apps[0]['id'], {})
                        appliancePost(RestURL.GMS_REACHABILITY, gms_json)
                        self.step.genStep("Waiting for 60 seconds to rediscover the appliance")
                        time.sleep(60)
                len_dis = len(get_apps)
                if len_dis >= 1 and get_apps[0]['applianceInfo']['reachabilityStatus'] == 1:
                    grp = {"id": self.group_id, "latitude": 0, "longitude": 0}
                    postGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED_APPROVE_ID % get_apps[0]['id'], grp)
                    self.step.genStep("Waiting for 180 seconds to synchronise the appliance with GMS...")
                    time.sleep(180)
                    break
            # verfiy that appliance has discovered
            out = self.gmsrest.getAppliancesNepk(sp['name'])
            self.step.genInfo("Appliance discovered on GMS: %s" % out)
            assert_true(out, "Appliance not discovered on Orch")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
            raise

    def getAppliancesNepk(self, hName):
        nepk = None
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for app in appliances:
            if app['hostName'] == hName:
                nepk = app['nePk']
        return nepk

    def removeAppliancesFromOrch(self, serial, nepk, hostname):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        if len(appliances) != 0:
            for appliance in appliances:
                if appliance['serial'].replace('-', '') == serial or appliance['hostName'] == hostname:
                    # self.nepks = appliance['id']
                    deleteGmsRestSession(GmsRestURL.APPLIANCE_DELETEFORDISCOVERY_ID % nepk)
                    time.sleep(20)
                    break
        time.sleep(60)
        discovered = getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED)
        deny_delete_list = []
        for vxoa in discovered:
            if vxoa["applianceInfo"]["serial"].replace('-', '') == serial or vxoa["applianceInfo"]["hostname"] == hostname:
                deny_delete_list.append(vxoa['portalObjectId'])
        self.step.genStep("Adding all denied Appliance for delete")
        denied = getGmsRestSession(GmsRestURL.APPLIANCE_DENIED)
        for vxoa in denied:
            if vxoa["applianceInfo"]["serial"].replace('-', '') == serial or vxoa["applianceInfo"]["hostname"] == hostname:
                deny_delete_list.append(vxoa['portalObjectId'])
        if len(deny_delete_list) != 0:
            deny_delete = {"DeniedAppliancePortalObjectId": deny_delete_list}
            postGmsRestSession(GmsRestURL.APPLIANCE_DENIED_DELETE, deny_delete)

    def getSerial(self, account, hName):
        serial = None
        acc = getPortalRestSession(PortalRestURL.ACCOUNT)
        acc_id = [x for x in acc if x['name'] == account][0]['_id']
        appliances = getPortalRestSession(PortalRestURL.APPLIANCE_ACCOUNT % acc_id)
        for app in [x for x in appliances if x['hostname'] == hName]:
            serial = app['serial'].split("-")[0]
            break
        return serial

    def removeAppliancesFromPortal(self, account, serial, hostname):
        """
        Decommissioning appliance from portal
        Delete the appliance from the provisioned appliance menu in portal.
            *reference POR-1484
        """
        acc = getPortalRestSession(PortalRestURL.ACCOUNT)
        acc_id = [x for x in acc if x['name'] == account][0]['_id']
        appliances = getPortalRestSession(PortalRestURL.APPLIANCE_ACCOUNT % acc_id)
        for app in [x for x in appliances if (str(serial) in x['serial'] or hostname in x['hostname'])]:
            self.step.genStep("uuid: %s serial: %s" % (app['uuid'], app['serial']))
            deletePortalRestSession(PortalRestURL.APPLIANCE_ID % app['uuid'])
            time.sleep(5)

    def upgrade_vm_image(self, vmip, spssession=None, ssh_private_key=None, password=None, wait_time=300, sleep_time=30):

        branch = os.environ['VXOA_BRANCH']
        latest_build = New_appliancehelper.getLatestImageVersion(branch)
        image_name = "image-" + latest_build + ".img"
        image_url = ("http://" + lab_credentials.get('ip_2170') + "/builds/latest/") + image_name
        self.step.genStep("current working directory: %s" % os.getcwd())
        self.step.genStep("abspath of working directory: %s" % os.path.abspath(os.getcwd()))
        self.step.genStep("Download the image: %s from url: %s" % (image_name, image_url))
        os.system("curl %s -o %s" % (image_url, image_name))
        image_name_path = os.path.abspath(os.getcwd()) + "/" + image_name
        self.step.genInfo("Build image downloaded in %s" % image_name_path)
        self.step.genStep("Upgrading oracle Ecorg VM image to %s" % image_name)
        os.system("chmod 400 " + ssh_private_key)
        os.system("scp -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no -i %s %s admin@%s:/var/opt/tms/images/" % (ssh_private_key, image_name_path, vmip))
        resp = spssession.execute(("image install scp://admin:%s@" + lab_credentials.get('ip_2727') + "/var/opt/tms/images/%s") % (password, image_name))
        self.step.genStep("response: %s" % str(resp))
        count = 0
        while count < wait_time:
            resp = spssession.execute("show image status")
            self.step.genStep(str(resp))
            if "The image file is not found" in resp or "FAIL:" in resp:
                self.step.genStep("Unable to find image file at url: " + image_name)
                break
            if "Installed the boot image successfully" in resp:
                time.sleep(10)
                self.step.genInfo("Image upgrade successful.")
                self.step.genInfo("Rebooting the appliance. wait for some time to come up with new image.")
                spssession.execute("boot system next")
                spssession.execute("write memory")
                spssession.execute_async('reboot')
                time.sleep(200)
                sessionobj = {
                    'mgmt_addr': vmip,
                    'username': self.default_user,
                    'password': None
                }
                spssession = ApplianceSession(sessionobj, user=self.default_user, ssh_private_key=ssh_private_key)
                res = spssession.execute("show version")
                if latest_build in res:
                    self.step.genInfo("Appliance upgraded to latest build: %s" % latest_build)
                    return True
            else:
                self.step.genInfo("Waiting for the message 'Installed the boot image successfully'")
                time.sleep(sleep_time)
                count = count + sleep_time
        self.step.genStep("Upgrade failed for oracle Ecorg VM image to %s" % image_url)
        return False

    def enablescpandsftp(self, spssession):

        applianceCliToShell(spssession)
        spssession.execute("rm -f /var/opt/tms/output/bootmgr_pass*")
        spssession.execute("sc write memory")
        filename = "/var/opt/tms/.debug_default_db"
        cmd = "cat " + filename + " |grep -i 'permitscpsftp'"
        result = spssession.execute(cmd)
        if not result:
            spssession.execute('echo "/ssh/server/permitscpsftp,bool,true" >> ' + filename)
        cmd = "cat " + filename + " |grep -i 'password'"
        result = spssession.execute(cmd)
        if not result:
            spssession.execute("echo '/system/bootmgr/password,string,\"\"' >> " + filename)
        cmd = "cat " + filename + " |grep -i 'pam_tally'"
        result = spssession.execute(cmd)
        if not result:
            spssession.execute("echo '/aaa/pam_tally/deny,uint32,0' >> " + filename)
        applianceShellToCli(spssession)
        spssession.execute('reboot empty-db')
        spssession.close()
        self.step.genInfo("Wait for 120 seconds...")
        time.sleep(120)

    def appliance_config(self, spssession):

        self.step.genStep("Resetting the password of the instance ip:  %s and default_user %s" % (
        self.vnic.public_ip, self.default_user))
        self.resetpassword(spssession, self.default_user, self.new_password)
        self.step.genStep("Change the hostname of the instance to %s" % self.host_name)
        spssession.execute("hostname %s" % self.host_name)
        spssession.execute("wr mem")
        time.sleep(30)

        spssession.execute("reboot")
        spssession.close()
        self.step.genInfo("Wait for 120 seconds...")
        time.sleep(120)

    def deploy_ecv_oracle(self):
        self.step.genStep("Image id: %s" % self.image_ocid)
        self.step.genStep("Creating vcn...")
        self.vcn_id = self.create_vcn()
        time.sleep(5)
        self.step.genStep("Creating subnet...")
        self.subnet_id  = self.create_subnet(self.vcn_id)
        time.sleep(10)
        self.step.genStep("Creating internet gateway...")
        self.internet_gateway_id = self.create_internet_gateway(self.vcn_id)
        time.sleep(10)
        self.default_route_table_id = self.get_route_table_id(self.vcn_id, self.route_table_name)
        time.sleep(5)
        self.update_route_table(self.default_route_table_id, self.internet_gateway_id)
        self.security_list_id = self.get_security_list_id(self.vcn_id, self.security_list_name)
        time.sleep(10)
        self.step.genStep("Updating security list...")
        self.update_security_list(self.security_list_id)
        time.sleep(10)
        self.step.genStep("Creating Instance with image id: %s" % self.image_ocid)
        self.instance_id = self.create_ecv_instance(self.image_ocid)
        time.sleep(90)
        self.step.genStep("ECV Deployment Completed Successfully")
        self.step.genStep("Get the public ip of the instance")
        self.vnic = self.getInstanceVnicDetails(self.instance_id)
        self.step.genInfo("Public IP of the instance is: %s" % self.vnic.public_ip)
        sessionobj = {
            'mgmt_addr': self.vnic.public_ip,
            'username': self.default_user,
            'password': None
        }
        os.system("chmod 400 " + self.ssh_private_key)
        self.spssession = ApplianceSession(sessionobj, user=self.default_user, ssh_private_key=self.ssh_private_key)
        self.appliance_config(self.spssession)
        self.spssession.close()
        self.spssession = ApplianceSession(sessionobj, user=self.default_user, ssh_private_key=self.ssh_private_key)
        self.sps = [{'name': self.host_name, 'id': 4126, 'mgmt_addr': self.vnic.public_ip, 'login': self.default_user,
                     'password': self.new_password, 'init_script': '', 'role': 'spcli'}]
        self.step.genStep("Configuring portal and gms details on the appliance")
        self.config_portal_and_gms_details_on_appliance(self.spssession, self.sps[0])
        time.sleep(60)
        self.step.genStep("Enable SCP and SFTP on the appliance")
        self.enablescpandsftp(self.spssession)
        self.spssession.close()
        self.spssession = ApplianceSession(sessionobj, user=self.default_user, ssh_private_key=self.ssh_private_key)
        self.appliance_config(self.spssession)
        self.spssession.close()
        self.spssession = ApplianceSession(sessionobj, user=self.default_user, ssh_private_key=self.ssh_private_key)
        self.step.genStep("Configuring portal and gms details on the appliance")
        self.config_portal_and_gms_details_on_appliance(self.spssession, self.sps[0])
        time.sleep(60)
        self.step.genStep("Get the serial Number")
        self.serial = self.getSerial(self.portal_account_name, self.sps[0]['name'])
        self.step.genStep("serial Number: %s" % self.serial)
        self.step.genStep("Approve discovered appliance on GMS")
        self.approve_appliace_and_verfiy_on_gms(self.sps[0])
        self.step.genStep("Get the nepk of the appliance")
        self.nepk = self.getAppliancesNepk(self.sps[0]['name'])
        self.step.genInfo("Appliance nepk: %s" % self.nepk)
        self.step.genStep("Upgrade the appliance image to latest build")
        status = self.upgrade_vm_image(self.vnic.public_ip, spssession=self.spssession, ssh_private_key=self.ssh_private_key, password=self.new_password)
        if status:
            self.step.genStep("Upgrade the appliance image to latest build is successful")
        else:
            assert_false(True, "Upgrade the appliance image to latest build is failed")

    def tearDown(self):
        try:
            self.step.genStep("Upgrade the appliance image to latest build is successful")
            self.step.genStep("Remove appliance serial number %s from portal" % self.serial)
            self.removeAppliancesFromPortal(self.portal_account_name, self.serial, self.host_name)
            self.step.genStep("Remove appliance serial number %s from Orchestrator" % self.serial)
            self.removeAppliancesFromOrch(self.serial, self.nepk, self.host_name)
            self.step.genStep('Delete the instance, image  and other resource created in Oracle Cloud')
            if self.instance_id:
                self.delete_instance(self.instance_id)
            if self.default_route_table_id: # Delete Route Table
                self.remove_route_table_rules(self.default_route_table_id)
            if self.internet_gateway_id: # Delete Internet Gateway
                self.delete_internet_gateway(self.internet_gateway_id)
            if self.subnet_id: # Delete Subnet
                self.delete_subnet(self.subnet_id)
            if self.vcn_id: # Delete VCN
                self.delete_vcn(self.vcn_id)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


