import logging
import random
import re
import time

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp

from api.common.apmgm_dependency import TestCase
import requests
import lab_credentials
import time
import os
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.RestTools import RestTools
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
import json
import os
import New_appliancehelper
import paramiko
from paramiko import client



class SystemAzureLCTemp(SystemVxoaTemp, FlowsHelpers, object):
    """
    This is a template for Azure Lanside Connectivity testcases.
    author: Nithya Veluswamy
    """

    def init(self):
        pass

    def setUp(self):
        self.base_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.testbedname = os.environ['PYUNIT_TESTBED']
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        try:
            # self.traffic_src1 = self.drive_data['traffic_src'][0]
            # self.traffic_src2 = self.drive_data['traffic_src'][1]
            # self.traffic_src3 = self.drive_data['traffic_src'][2]
            # self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
            # self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
            # self.flow_src_ip3 = self.drive_data['flow_src_ip'][2]
            # self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
            # self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
            # self.flow_dst_ip3 = self.drive_data['flow_dst_ip'][2]
            # self.flow_dst_ip4 = self.drive_data['flow_dst_ip'][3]
            # self.flow_dst_ip5 = self.drive_data['flow_dst_ip'][4]
            # self.flow_dst_ip6 = self.drive_data['flow_dst_ip'][5]
            # self.app_location = self.drive_data["app_location"]
            # self.url1 = "https://" + self.flow_dst_ip1
            # self.url2 = "https://" + self.flow_dst_ip2
            # self.url3 = "https://" + self.flow_dst_ip3
            # self.url4 = "https://" + self.flow_dst_ip4
            # self.url5 = "https://" + self.flow_dst_ip5
            # self.url6 = "https://" + self.flow_dst_ip6
            # self.HA_apps = self.drive_data['HA_appliances']
            # self.nepk1 = self.gmsrest.getAppliancesNepk(self.HA_apps[0])
            # self.nepk2 = self.gmsrest.getAppliancesNepk(self.HA_apps[1])
            # self.zs_appls = self.drive_data['zscaler_appliances']
            # self.ports = self.drive_data['ports']
            # self.loopback_orch = self.drive_data["loopback_orch"]
            # self.loopback_orch_pool = self.loopback_orch[0]
            # self.loopback_orch_label = self.loopback_orch[1]
            self.azure_resource_group = self.drive_data["azure_resource_group"][0]
            self.azure_region = self.drive_data["azure_region"][0]
            self.azure_vnet_name = self.drive_data["azure_vnet_name"][0]

            self.azure_clientId = self.drive_data["azure_acct1_clientId"][0]
            self.azure_clientSecret = self.drive_data["azure_acct1_clientSecret"][0]
            self.azure_subscriptionId = self.drive_data["azure_acct1_subscriptionId"][0]
            self.azure_tenantId = self.drive_data["azure_acct1_tenantId"][0]
            self.azure_acct_name = self.drive_data["azure_acct1_name"][0]
            self.azure_rs_subnet = self.drive_data["azure_rs_subnet"][0]
            self.azure_rs_name = self.drive_data["azure_rs_name"][0]

            self.azure_lb_name = self.drive_data["azure_lb_name"][0]
            # self.azure_lb_subnet = self.drive_data["azure_lb_subnet"][0]
            self.azure_lb_frontend_ip = self.drive_data["azure_lb_frontend_ip"][0]
            self.azure_lb_probe_port = self.drive_data["azure_lb_probe_port"][0]

            self.azure_vhub_nva_name = self.drive_data["azure_vhub_nva_name"][0]
            self.azure_vhub_nva_scale_units = self.drive_data["azure_vhub_nva_scale_units"][0]
            self.azure_vhub_nva_asn = self.drive_data["azure_vhub_nva_asn"][0]
            self.azure_vhub_nva_ssh_pub_key = self.drive_data["azure_vhub_nva_ssh_pub_key"][0]
            self.azure_vhub_nva_vnet = self.drive_data["azure_vhub_nva_vnet"][0]
            self.azure_vhub_nva_region = self.drive_data["azure_vhub_nva_region"][0]

            self.azure_vedge_connect_name = self.drive_data["azure_vedge_connect_name"][0]
            self.azure_vedge_connect_vnet_cidr = self.drive_data["azure_vedge_connect_vnet_cidr"][0]
            self.azure_vedge_connect_instance_type = self.drive_data["azure_vedge_connect_instance_type"][0]
            self.azure_vedge_connect_instance_count = self.drive_data["azure_vedge_connect_instance_count"][0]
            self.azure_vedge_connect_avail_option = self.drive_data["azure_vedge_connect_availability_option"][0]
            self.azure_vedge_connect_region = self.drive_data["azure_vedge_connect_region"][0]
            self.azure_vedge_connect_ssh_pub_key = self.drive_data["azure_vedge_connect_ssh_pub_key"][0]

            self.azure_nm_label_name = self.drive_data["azure_nm_primary_label"][0]
            self.azure_nm_rule_name = self.drive_data["azure_nm_rule_name"][0]
            self.azure_nm_vwan_hub_name = self.drive_data["azure_nm_vwan_hub_name"][0]
            self.azure_nm_bgp_asn_pool_range_1 = self.drive_data["azure_nm_bgp_asn_pool_range"][0]
            self.azure_nm_bgp_asn_pool_range_2 = self.drive_data["azure_nm_bgp_asn_pool_range"][1]

            self.name = self.drive_data['a_name'][0]
            self.sub_id = self.drive_data['a_azure_account'][0]
            self.rgroup = self.drive_data['a_azure_account'][1]
            self.app_version = self.drive_data['a_azure_account'][2]
            self.tenant_id = self.drive_data['a_tenant_id'][0]
            self.client_id = self.drive_data['a_client_id'][0]
            self.client_secret = self.drive_data['a_client_secret'][0]
            self.azure_base_network_url = "https://management.azure.com/subscriptions/" + self.sub_id + "/resourceGroups/" + self.rgroup + "/providers/Microsoft.Network/"
            self.azure_base_compute_url = "https://management.azure.com/subscriptions/" + self.sub_id + "/resourceGroups/" + self.rgroup + "/providers/Microsoft.Compute/"
            self.azure_base_id = "/subscriptions/" + self.sub_id + "/resourceGroups/" + self.rgroup + "/providers/Microsoft.Network/"
            self.ssh_pub_key = self.drive_data['a_ssh_pub_key'][0]
            self.vm_name = self.drive_data['a_vm_instance1'][0]
            self.vnet = self.drive_data['a_vnet'][0]
            self.address = self.drive_data['a_addressesPrefix'][
                1]  # this should be of same index as of 'self.virtualNetworkCidr' using in tescase 04

            cwd = os.getcwd().split("/")
            full_path = "/".join(cwd[:len(cwd)])

            self.azurevm_key = full_path + "/testsuites/system/vxoa/Azure_LC/orch-private.pem"
            #self.azurevm_key = full_path + "/testsuites/gms/gms_configuration/gms_configuration_oneclickazure_deployment/orch-private.pem"
            # os.system(
            #     "chmod 600 " + full_path + "/testsuites/gms/gms_configuration/gms_configuration_oneclickazure_deployment/orch-private.pem")
            os.system(
                "chmod 600 " + full_path + "/testsuites/system/vxoa/Azure_LC/orch-private.pem")

                #
            # self. = self.zscaler_subscription[0]
            # self.zscaler_username = self.zscaler_subscription[1]
            # self.zscaler_password = self.zscaler_subscription[2]
            # self.zscaler_partnerkey = self.zscaler_subscription[3]
            # self.zscaler_domain = self.zscaler_subscription[4]
            # self.zscaler_polling_interval = self.zscaler_subscription[5]
            # self.zscaler_primary_labels = self.drive_data["zscaler_primary_labels"]
            # self.zscaler_backup_labels = self.drive_data["zscaler_backup_labels"]
            # if self.zscaler_backup_labels == ['']:
            #     self.zscaler_backup_labels = []
            # self.location_subnets = self.drive_data["location_subnets"]
            # self.tgs_name = [self.traffic_src1, self.traffic_src2]
            # if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
            # self.all_src_sess = []
            # self.all_dst_sess = []
            # self.src_sess1 = self.tgs[0]['tgsess']
            # self.all_src_sess.append(self.src_sess1)
            # self.src_sess2 = self.tgs[1]['tgsess']
            # self.all_src_sess.append(self.src_sess2)
            # self.src_ip = None
            # self.dst_ip = None
            # self.spsessions = list(map(lambda x: ApplianceSession(x), self.sps))
            # self.beyond9200 = compareApplianceVersion(self.spsessions[0], '<redacted-ip>')
            # self.beyond9114 = compareApplianceVersion(self.spsessions[0], '<redacted-ip>')
            # self.beyond9600 = compareApplianceVersion(self.spsessions[0], '<redacted-ip>')
            # self.wanem_session = session.Wan_Emulator(ApMgmGlobals.getTestbed().WEs()[0])
            # self.delayloss_int = self.drive_data["delay_loss_ints"]
            # self.sl_name = self.drive_data["sub_location"]
            # self.sl_subnets = self.drive_data["sub_location_subnets"]
            # self.sl_subnet1 = self.drive_data['subnet1'][0]
            # self.sl_subnet2 = self.drive_data['subnet2'][0]
            # self.sl_subnet3 = self.drive_data['subnet3'][0]
            # self.sl_subnet4 = self.drive_data['subnet4'][0]
            # self.sl_subnet5 = self.drive_data['subnet5'][0]
            self.init()  # Testcase specific init will override this
            # 2410 E CamelBack Rd,Phoenix,Arizona,85016,US


        except:
            pass
        # self.gateway_options = None
        self.step.genInfo("Completed Initial setup")

    # def _add_Lan_WAN_label(self, interface=None, sp=None, lable=None, type=None):
    #     label_id = self.get_label_id(label_names=[lable], int_type=type)
    #     self.output = applianceGetBySp(RestURL.DEPLOYMENT, sp)
    #     status = False
    #     for j, i in enumerate(self.output["modeIfs"]):
    #         if i["ifName"] == interface:
    #             self.output["modeIfs"][j]["applianceIPs"][0]["label"] = label_id[0]
    #             status = True
    #         else:
    #             continue
    #     appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=self.output, sp=sp)
    #     return status

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            # self.abortTraffic()
            self.resetFlows()
            self.tearDown_case()
            for src_sess in self.all_src_sess:
                src_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def tearDown_case(self):
        pass

    def check_azure_acct_connectivity(self, expected="up"):
        self.step.genInfo("Checking zscaler connectivity")
        status_dict = {1: "up", 0: "down"}
        output = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_CONNECTIVITY)
        status = output['connectivity']
        if status_dict[status] == expected:
            return True
        return False

    def check_subscription(self, cloud=None, username=None, partnerkey=None, domain=None):
        subscription_data = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_SUBSCRIPTION)
        if cloud == subscription_data["cloud"] and username == subscription_data["username"] and partnerkey == \
                subscription_data["partnerKey"] and domain == subscription_data["domain"]:
            return True
        else:
            return False

    def add_azure_acct_in_subscription(self, clientId=None, clientSecret=None, id=None, name=None, subscriptionId=None, tenantId=None):
        self.step.genStep("Adding Azure Acct in subscription")
        if clientId is None:
            clientId = self.azure_clientId
        if clientSecret is None:
            clientSecret = self.azure_clientSecret
        if name is None:
            name = self.azure_acct_name
        if subscriptionId is None:
            subscriptionId = self.azure_subscriptionId
        if tenantId is None:
            tenantId = self.azure_tenantId
        data = {
            "clientId": clientId,
            "clientSecret": clientSecret,
            "id": '',
            "name": name,
            "subscriptionId": subscriptionId,
            "tenantId": tenantId
        }

        result= postGmsRestSession(GmsRestURL.AZURE_ACCT, data)
        self.azute_acct_id = result[0]
        self.step.genInfo("Azure Acct added in subscription with ID %s for account Name %s" % (self.azute_acct_id,self.azure_acct_name))

    def get_azure_acct_id(self,azureAcctName):
        self.step.genStep("Getting Azure Acct ID")
        output = getGmsRestSession(GmsRestURL.AZURE_GET_ACCT)
        id = None
        for i in output:
            if i['name'] == azureAcctName:
                id = i['id']
        if id == None:
            self.step.genInfo("Azure Acct ID not found")
            assert()
        return id

        azure_acct_id = output[0]['id']
        self.step.genInfo("Azure Acct ID is %s" % azure_acct_id)
        return azure_acct_id

    def delete_azure_acct_in_subsribtion(self,azureAcctName):
        id = self.get_azure_acct_id(azureAcctName)
        deleteGmsRestSession(GmsRestURL.AZURE_DEL_ACCT % id)
        self.step.genInfo("Azure Account Deleted")


    def deploy_route_server(self,rs_name,azure_acct_name, resource_group, region, vnet_name,rs_subnet):
        id = self.get_azure_acct_id(azure_acct_name)
        data ={
            "provider":"azure_route_server",
            "name":rs_name,
            "accountId":id,
            "resourceGroup":resource_group,
            "region":region,
            "vnetName":vnet_name,
            "subnetId": "/subscriptions/"+self.azure_subscriptionId+"/resourceGroups/"+resource_group+"/providers/Microsoft.Network/virtualNetworks/"+vnet_name+"/subnets/RouteServerSubnet",
            "subnetIpMask":rs_subnet,
            "comment":""
        }
        result = postGmsRestSession(GmsRestURL.AZURE_DEP_ROUTESERVER, data)
        self.rs_id = result[0]
        self.step.genInfo("Route Server Deployed Successfully. RS id of %s is %s" % (rs_name,self.rs_id))
        return result

    def terminate_route_server(self,rs_id):
        deleteGmsRestSession(GmsRestURL.AZURE_TERMINATE_ROUTESERVER % rs_id)
        time.sleep(1000)
        self.step.genInfo("Route Server Terminated Successfully")

    def get_route_server_id(self,rs_name):
        self.step.genStep("Getting Route Server ID")
        output = getGmsRestSession(GmsRestURL.AZURE_GET_ROUTESERVER)
        id = None
        for i in output:
            if i['name'] == rs_name:
                id = i['id']
        if id == None:
            self.step.genInfo("Route Server ID not found")
            assert()
        self.step.genInfo("Route Server ID of %s is %s" % (rs_name,id))
        return id

    def check_route_server_status(self,rs_name):
        self.step.genStep("Checking Route Server status")
        output = getGmsRestSession(GmsRestURL.AZURE_DEP_ROUTESERVER_STATUS)
        pass


    def deploy_load_balancer(self,lb_name,azure_acct_name, resource_group, region, vnet_name,probe_port,frontend_ip):
        acct_id = self.get_azure_acct_id(azure_acct_name)
        sub_id =  "/subscriptions/"+self.azure_subscriptionId+"/resourceGroups/"+resource_group+"/providers/Microsoft.Network/virtualNetworks/"+vnet_name+"/subnets/default"
        data = {
            "provider": "azure_load_balancer",
            "name": lb_name,
            "accountId": acct_id,
            "resourceGroup": resource_group,
            "region": region,
            "vnetName": vnet_name,
            "comment": "",
            "probePort": probe_port,
            "subnetId": sub_id,
            "frontendIpAddress": frontend_ip
        }
        result = postGmsRestSession(GmsRestURL.AZURE_DEPLOY_LOADBALANCER, data)
        self.lb_id = result[0]
        self.step.genInfo("Load Balancer Deployed Successfully. LB id of %s is %s" % (lb_name,self.lb_id))

    def get_load_balancer_id(self,lb_name):
        self.step.genStep("Getting Load Balancer ID")
        output = getGmsRestSession(GmsRestURL.AZURE_GET_LOADBALANCER)
        id = None
        for i in output:
            if i['name'] == lb_name:
                id = i['id']
        if id == None:
            self.step.genInfo("Load Balancer ID not found")
            assert()
        self.step.genInfo("Load Balancer ID of %s is %s" % (lb_name,id))
        return id

    def terminate_load_balancer(self,lb_id):
        deleteGmsRestSession(GmsRestURL.AZURE_TERMINATE_LOADBALANCER % lb_id)
        time.sleep(500)
        self.step.genInfo("Load Balancer %s with ID %s Terminated Successfully" % (self.azure_lb_name,lb_id))

    def check_load_balancer_status(self,lb_name):
        self.step.genStep("Checking Load Balancer status")
        output = getGmsRestSession(GmsRestURL.AZURE_GET_LOADBALANCER)
        pass

    def verify_load_balancer_deploy_status(self,lb_id,expect_status=None):
        self.step.genStep("Verifying Load Balancer deployment status")
        output = getGmsRestSession(GmsRestURL.AZURE_DEP_LOADBALANCER_STATUS % lb_id)
        status = output[0]['status']
        self.step.genInfo("Load Balancer deployment status is %s" % status)
        if expect_status is not None:
            if status == expect_status:
                return True
            else:
                return False

    def verify_route_server_deploy_status(self,rs_id,exp_status=None):
        self.step.genStep("Verifying Route Server deployment status")
        output = getGmsRestSession(GmsRestURL.AZURE_DEP_ROUTESERVER_STATUS % rs_id)
        status = output[0]['status']
        self.step.genInfo("Route Server deployment status is %s" % status)
        if exp_status is not None:
            if status == exp_status:
                return True
            else:
                return False

    def deploy_vhub_nva(self,vhub_nva_name,azure_acct_name, resource_group, region, vnet_name,scale_units,asn,ssh_pub_key):
        self.step.genStep("Deploying VHub NVA %s in Azure" % vhub_nva_name)
        acct_id = self.get_azure_acct_id(azure_acct_name)
        data = {
            "name": vhub_nva_name,
            "accountId": acct_id,
            "provider": "azure_nva",
            "region": region,
            "resourceGroup": resource_group,
            "virtualHubId": "/subscriptions/"+self.azure_subscriptionId+"/resourceGroups/"+resource_group+"/providers/Microsoft.Network/virtualHubs/"+vnet_name,
            "edgeConnectRelease": "9.3.70",
            "scaleUnit": int(scale_units),
            "edgeConnectASN": asn,
            "sshPublicKey": ssh_pub_key,
            "comment": ""
        }
        result = postGmsRestSession(GmsRestURL.AZURE_DEPLOY_VHUB_NVA, data)
        time.sleep(800)
        self.vhub_nva_id = result[0]
        self.step.genInfo("NVA VHUB Deployed Successfully. NVA VHUB id of %s is %s" % (vhub_nva_name,self.vhub_nva_id))

    def terminate_vhub_nva(self,vhub_nva_id):
        deleteGmsRestSession(GmsRestURL.AZURE_TERMINATE_VHUB_NVA % vhub_nva_id)
        time.sleep(600)
        self.step.genInfo("Vhub NVA %s with ID %s Terminated Successfully" % (self.azure_vhub_nva_name,vhub_nva_id))

    def verify_vhub_nva_deployment_status(self,vhub_nva_id,exp_status=None):
        self.step.genStep("Verifying VHub NVA deployment status")
        output = getGmsRestSession(GmsRestURL.AZURE_GET_VHUB_NVA_STATUS % vhub_nva_id)
        status = output['status']
        self.step.genInfo("VHub NVA deployment status is %s" % status)
        if exp_status is not None:
            if status == exp_status:
                return True
            else:
                return False

    def get_vhub_nva_id(self,vhub_nva_name):
        self.step.genStep("Getting VHub NVA ID")
        output = getGmsRestSession(GmsRestURL.AZURE_GET_VHUB_NVA)
        id = None
        for i in output:
            if i['name'] == vhub_nva_name:
                id = i['id']
        if id == None:
            self.step.genInfo("VHub NVA ID not found")
            assert()
        self.step.genInfo("VHub NVA ID of %s is %s" % (vhub_nva_name,id))
        return id


    def deploy_vedge_connect(self,vedge_connect_name,azure_acct_name, resource_group, region,vnet_cidr,
                             instance_type,avail_option,ssh_pub_key):
        self.step.genStep("Deploying vEdgeConnect %s in Azure" % vedge_connect_name)
        acct_id = self.get_azure_acct_id(azure_acct_name)
        data ={
            "name": vedge_connect_name,
            "accountId": acct_id,
            "provider":"azure",
            "region":region,
            "resourceGroup":resource_group,
            "useExistingVirtualNetworkCidr":False,
            "virtualNetworkCidr":vnet_cidr,
            "existingVirtualNetworkName":"",
            "existingSubnets":{
                "mgmt0":"",
                "wan0":"",
                "lan0":""
            },
            "bandwidth":"1000",
            "boost":False,
            "instanceType":instance_type,
            "availabilityOption":avail_option,
            "vhdUri":"",
            "sshPublicKey":ssh_pub_key,
            "azureTags":"",
            "comment":"",
            "numInstances":1,
            "instances":[
                {
                    "index":1,
                    "availabilityZone":"1",
                    "tag":'null'
                }
            ]
        }
        result = postGmsRestSession(GmsRestURL.AZURE_DEPLOY_VEDGE_CONNECT, data)
        self.vedge_connect_id = result[0]
        self.step.genInfo("vEdge Connect Deployed Successfully. vEdge Connect id of %s is %s" % (vedge_connect_name,self.vedge_connect_id))

    def get_vedge_connect_id(self,vedge_connect_name):
        self.step.genStep("Getting vEdge Connect ID")
        output = getGmsRestSession(GmsRestURL.AZURE_GET_VEDGE_CONNECT)
        id = None
        for i in output:
            if i['name'] == vedge_connect_name:
                id = i['id']
        if id == None:
            self.step.genInfo("vEdge Connect ID not found")
            assert()
        self.step.genInfo("vEdge Connect ID of %s is %s" % (vedge_connect_name,id))
        return id

    def terminate_vedge_connect(self,vedge_connect_id):
        deleteGmsRestSession(GmsRestURL.AZURE_TERMINATE_VEDGE_CONNECT % vedge_connect_id)
        self.step.genInfo("Waiting for 10 mins for VEdge Connect termination to complete...")
        time.sleep(600)
        self.step.genInfo("vEdge Connect %s with ID %s Terminated Successfully" % (self.azure_vedge_connect_name,vedge_connect_id))

    def verify_vedge_connect_deployment_status(self,vedge_connect_id,exp_status=None):
        self.step.genStep("Verifying vEdge Connect deployment status")
        output = getGmsRestSession(GmsRestURL.AZURE_DEP_VEDGE_CONNECT_STATUS % vedge_connect_id)
        status = output['status']
        self.step.genInfo("vEdge Connect deployment status is %s" % status)
        if exp_status is not None:
            if status == exp_status:
                return True
            else:
                return False

    def update_lan_interfaces_azure_network_manager(self,pri_labels):

        self.step.genStep("Updating  Azure Network Manager Lan interfaces with labels")
        label_ids_list = []
        for label in pri_labels:
            id= self.get_label_id(label_names=[label], int_type="lan")
            label_ids_list.append(id)

        self.step.genInfo("Label ids list is %s" % label_ids_list)

        data = { "ids":[label_ids_list,[]]}

        output = postGmsRestSession(GmsRestURL.AZURE_NM_UPDATE_LANINTERFACES,data)
        self.step.genInfo("Azure Network Manager Lan interfaces updated with labels %s" % pri_labels)

    def associate_vwan_azure_network_manager(self,azure_acct_name,resource_group,vwan_name_list):
        self.step.genStep("Associating Azure Virtual WAN to Azure Network Manager")
        acct_id = self.get_azure_acct_id(azure_acct_name)
        data = {
            "accountId": acct_id,
            "resourceGroup": resource_group,
            "virtualWanName": vwan_name
        }
        output = postGmsRestSession(GmsRestURL.AZURE_NM_ASSOCIATE_VWAN,data)
        self.step.genInfo("Azure Virtual WAN %s associated to Azure Network Manager" % vwan_name_list)


    def createAccount(self,name, sub_id , tenantId, clientId , clientSecret):
        data = {
                "name": name,
                "subscriptionId": sub_id,
                "tenantId": tenantId,
                "clientId":clientId,
                "clientSecret":clientSecret
            }
        postGmsRestSession(GmsRestURL.EC_Azure_ACCOUNT, data)


    def validateAccountCreated(self,name,sub_id,tenantId,clientId,clientSecret):
        accounts = getGmsRestSession(GmsRestURL.EC_Azure_ACCOUNT)
        for account in accounts:
            if account["name"] == name:
                assert_equal(account["subscriptionId"] , sub_id)
                assert_equal(account["tenantId"] , tenantId)
                assert_equal(account["clientId"] , clientId)
                #assert_equal(account["clientSecret"] , clientSecret)
                self.step.genInfo("Account Created")
                break
            else:
                raise Exception("Account not created")


    def getAccountID(self,name='TestAccount'):
        accounts = getGmsRestSession(GmsRestURL.EC_Azure_ACCOUNT)
        for acc in accounts:
            if acc['name'] == name:
                return acc['id']


    def delAccount(self,id=''):
        deleteGmsRestSession(GmsRestURL.EC_Azure_ACCOUNT_ID % id)


    def deploy_azure_EC(self,data):

        if data == None:
            data = {
                "id": 11,
                "accountId": self.accountID,
                "provider": "azure",
                "name": self.name,
                "boost": False,
                "bandwidth": "100",
                "numInstances": 1,
                "virtualNetworkCidr": self.vpcCidr,
                "region": self.region,
                "resourceGroups": self.rgroup,
                "ssh_public_key": self.ssh_public_key,
                "instanceType": self.instance,
                #"availability_opt": "Availability Set",
                #"storageAccountName": "spac4977797870",
                "azureTags": "owner=Vasundhara,Name=Appliance Deployement",
                "comment": "",
                "instances": [
                    {
                        "index": 11,
                        "availabilityZone": None,
                        "Appliance Tag": ""
                    }
                ]
            }

        postGmsRestSession(GmsRestURL.EC_Azure_DEPLOYMENT,self.data)

    def validateupgradeappliance(self,data):

        task = postGmsRestSession(GmsRestURL.VALIDATEAPPLIANCEUPGRADE, data)
        logger.info("Compatibility check: %s" % task)
        try:
            version=task['appliances'][0]['upgradable'][0]
            logger.info("version check: %s" % version)
            if bool(version):
                logger.info("version supported %s" % version)
            else :
                logger.info("version not supported")

        except:
            print("version not supported")

    def verifyECDeploymentStatus(self,ecID):
        for i in range(20):
            self.step.genInfo("Fetching Deployment status iteration %s" %i)
            gmsdeploymentstatus = getGmsRestSession(GmsRestURL.EC_Azure_DEPLOYMENT_STATUS % ecID)
            self.step.genInfo("Loop count: %s" % i)
            self.step.genInfo("Deployment Status %s" % gmsdeploymentstatus['status'])
            if gmsdeploymentstatus['status'] == 3:
                self.step.genInfo("Deployment Status SUCCESS")
                return
            else:
                time.sleep(20)
        assert_true(False,"Time exceeded for EC Deployment")

    def verifyECDeleteStatus(self,ecID):
        for i in range(20):
            self.step.genInfo("Fetching Deployment status iteration %s" %i)
            gmsdeploymentstatus = getGmsRestSession(GmsRestURL.EC_AWS_DEPLOYMENT_STATUS % ecID)
            if gmsdeploymentstatus['status'] == 5:
                self.step.genInfo("Delete Status SUCCESS")
                return
            else:
                time.sleep(20)
        assert_true(False,"Time exceeded for EC Deletion")


    def getEdgeConnectID(self,name='ECV-Dep1'):
        edgeConnects = getGmsRestSession(GmsRestURL.EC_Azure_DEPLOYMENT)
        for ec in edgeConnects:
            if ec['name'] == name:
                return ec['id']
        self.step.genInfo("appliance id is %s",ec[id])

    def deleteazureEC(self,ecID):
        deleteGmsRestSession(GmsRestURL.ECV_Azure % ecID)

    def deploy_ecv_regionNotAvialable(self):

        availabilityZones = getGmsRestSession("cloudDeployment/aws/dependencies/availability-zones?_")[self.accountID]

        for availabilityZone in availabilityZones:
            if availabilityZones[availabilityZone]['availabilityZones'] == []:
                disabledRegion = availabilityZone
                break
        cookie = createGmsRestSession()
        host = GmsTestGlobals.getGMSHost()
        tail_url = 'cloudDeployment/aws/dependencies/ssh-keys?accountId=%s&region=%s&_' % (self.accountID,disabledRegion)
        url = "https://" + host['mgmt_addr'] + "/gms/rest/" + tail_url
        #data = json.dumps(post_data)
        logger.info("Post data to GMS Rest. URL:%s. Cookie:%s." % (url, cookie))
        responce = requests.get(url, headers={'Content-Type': 'application/json', 'Cookie': cookie},
                                 verify=False)
        assert_equal(responce['status_code'],500)
        assert_equal(responce['reason'], 'Internal Server Error')
        assert_equal(responce['text'], 'Failed to get SSH keys info')

    def maxElasticIpQuta(self,region_name="ap-southeast-2"):
        result = self.ec2client2.describe_account_attributes()
        maxelasticIpQuta = 0
        for accountAttribute in result['AccountAttributes']:
            if accountAttribute['AttributeName'] == 'max-elastic-ips':
                maxelasticIpQuta = accountAttribute['AttributeValues'][0]['AttributeValue']
        #return maxelasticIpQuta
        addresses_dict = self.ec2client2.describe_addresses()
        avialableIps = 5
        avialableIps = len(addresses_dict)

        return (int(maxelasticIpQuta) - avialableIps)

        #ips = self.ec2client1.get_all_addresses()
        res = self.ec2client1.describe_addresses()
        #self.step.genInfo("ips %s" %res)
        # response = self.ec2client1.describe_addresses(
        #     Filters=[
        #         {
        #             'Name': 'tag:Name',
        #             'Values': ['my-elastic-ip']
        #         }
        #     ]
        # )
        self.step.genInfo("ips %s" % response)

    def get_instances(self,name="Natasha-ECV-Dep1"):
        """
        Get info of all elastic ips in current appliance region

        appliance: index number of self.sp_name
        Type: int
        """

        Myec2 = self.ec2client1.describe_instances()
        for instance in Myec2['Reservations']:
            for tags in instance['Instances'][0]['Tags'] :
                if name in tags['Value']:
                    instanceId = instance['Instances'][0]['InstanceId']
                    self.publicIP = instance['Instances'][0]['PublicIpAddress']
                    self.securityGroupID = instance['Instances'][0]['SecurityGroups'][0]['GroupId']
                    return instanceId

    def ssh_login(self,hostname, username, **kwargs):
        """ SSH login to resources- but try atleast for a couple minutes."""
        wait = 0
        while wait < 3:
            wait = wait + 1
            try:
                self.step.genInfo("Deployment Status SUCCESS")
                self.step.genStep("Logging into %s as %s: attempt %s" % (hostname, username, wait))
                ssh = paramiko.SSHClient()
                ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
                if 'key_filename' in kwargs:
                    ssh.connect(hostname=hostname, username=username, key_filename=kwargs['key_filename'])
                elif 'password' in kwargs:
                    ssh.connect(hostname=hostname, username=username, password=kwargs['password'])
                self.step.genStep('Connected to %s' % hostname)
                return ssh
            except paramiko.AuthenticationException as e:
                raise Exception(e)
            except Exception as e:
                raise Exception(e)
            time.sleep(1)
        return None

    def check_ssh_login(self,hostname, username, **kwargs):
        """ SSH login to resources- but try atleast for a couple minutes."""
        wait = 0
        while wait < 3:
            wait = wait + 1
            try:
                self.step.genInfo("Deployment Status SUCCESS")
                self.step.genStep("Logging into %s as %s: attempt %s" % (hostname, username, wait))
                ssh = paramiko.SSHClient()
                ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
                if 'key_filename' in kwargs:
                    ssh.connect(hostname=hostname, username=username, key_filename=kwargs['key_filename'])
                elif 'password' in kwargs:
                    ssh.connect(hostname=hostname, username=username, password=kwargs['password'])
                self.step.genStep('Connected to %s' % hostname)
                return ssh
            except paramiko.AuthenticationException as e:
                pass
                logger.info("'Bad authentication type'")

            time.sleep(1)
        return None

    def ssh_logout(self,ssh_client):
        ssh_client.close()

    def checkHttpsLogintoEC2instance(self, publicIP, user='admin', password=None):
        self.step.genInfo("Blocking admin/admin username and password for https")
        if password is None:
            password = lab_credentials.get('lab_password')
        url = 'https://' + publicIP + '/rest/json/login'
        data = json.dumps({"user": user, "password": password}).encode("utf-8")
        request = urllib.request.Request(url, data, {'Content-Type': 'application/json'})
        try:
            response = urllib.request.urlopen(request)
            assert_false(response.code, 201)
            assert_false(response.msg, 'Invalid Authentication')

        except urllib.error.HTTPError as e:
            pass
            logger.info("Exception: HTTP Error 401: Unauthorized")
            logger.info("admin/admin username and password for all UI are blocked")


    def HttpsLogintoEC2instance(self, publicIP, user='admin', password=None):
        if password is None:
            password = os.environ.get("APPLIANCE_ADMIN_PASSWORD", "<set-appliance-admin-password>")
        url = 'https://' + publicIP + '/rest/json/login'
        data = json.dumps({"user": user, "password": password}).encode("utf-8")
        request = urllib.request.Request(url, data, {'Content-Type': 'application/json'})
        response = urllib.request.urlopen(request)
        # response = json.loads(response.read().decode())
        assert_equal(response.code,200)
        assert_equal(response.msg, 'OK')
        cookie = ""
        for item in response.headers.items():
            if "Set-Cookie" in item:
                cookie = cookie + "," + item[1]
        #cookie = response.info().dict['set-cookie']
        if 'vxoaSessionID' in cookie:
            vxoa_session_id = re.findall(r'(vxoaSessionID=.*?);', cookie)[0]
            cookie = vxoa_session_id
        return cookie



    def analyseServerlog(self,name):
        self.step.genStep('Orch Session')
        self.pem_key_location = "./testsuites//gms//gms_configuration//gms_ecv_cloud_deployment//"
        self.key_name = "Natasha-key-NCal"
        self.ssh_key_file = os.path.join(self.pem_key_location, "%s.pem" % self.key_name)
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        ssh.connect(hostname=(lab_credentials.get('ip_2528')), username="ec2-user", key_filename=self.ssh_key_file)
        time.sleep(30)
        ssh.exec_command('sudo cd /home/gms/gms/terraform')
        stdin, stdout, stderr = ssh.exec_command('sudo cat /home/gms/gms/logs/%s' % name+"-cloud-deployment.log")
        error = "Error: Error creating EIP: AddressLimitExceeded: The maximum number of addresses has been reached"
        output = stdout.readlines()
        ssh.close()
        for result in output:
            if error in result:
                self.step.genStep('result')
                return
        else:
            assert_true(False, "Error messege not found in log")




    def verifyDeploymentInfo(self,name,ectag):
        self.step.genStep('Fetch Deployment Info of TG from Orch ')
        OrchECDetails = {}
        edgeConnects = getGmsRestSession(GmsRestURL.EC_Azure_DEPLOYMENT)
        for ec in edgeConnects:
            if ec['name'] == name:
                OrchECDetails['name'] = ec['name']
                OrchECDetails['region'] = ec['region'],
                OrchECDetails['virtualNetworkCidr'] = ec['virtualNetworkCidr']
                OrchECDetails['instanceType'] = ec['instanceType']
                OrchECDetails['numInstances'] = ec['numInstances']
                OrchECDetails['bandwidth'] = ec['bandwidth']
                OrchECDetails['provider'] = ec['provider']
                OrchECDetails['azureTags'] = ec['azureTags']
                OrchECDetails['boost'] = ec['boost']
                OrchECDetails['instances'] =ec['instances']
                OrchECDetails['availabilityOption'] = ec['availabilityOption']


        OrchinstanceInfo = []
        if len(OrchECDetails['instances']) > 0:
            for i in range(len(OrchECDetails['instances'])):
                OrchinstanceInfo.append(OrchECDetails['instances'][i])

        # instanceinfoDetails = []
        # self.step.genStep('Fetch Deployment Info of EC instance from Azure ')
        # ec2 = self.ec2client1.describe_instances()
        # for instance in ec2['Reservations']:
        #     for instanceinfo in instance['Instances']:
        #         for tag in instanceinfo['Tags']:
        #             if (ectag in tag['Value']) and (instanceinfo['State']['Name'] =='running'):
        #                 instanceinfoDetails.append(instanceinfo)
        #                 break
        #
        # for i in range(len(OrchinstanceInfo)):
        #     for orchInstance in OrchinstanceInfo:
        #         if orchInstance['mgmt0PublicIp'] == instanceinfoDetails[i]['PublicIpAddress']:
        #             assert_equal(instanceinfoDetails[i]['KeyName'],OrchECDetails['sshKeyName'])
        #             assert_equal(instanceinfoDetails[i]['ImageId'],OrchECDetails['amiId'])
        #             assert_equal(instanceinfoDetails[i]['InstanceType'],OrchECDetails['instanceType'])
        #             assert_equal(instanceinfoDetails[i]['Placement']['AvailabilityZone'],orchInstance['availabilityZone'])
        #
        #             for tag in instanceinfoDetails[i]['Tags']:
        #                 if tag['Key'] in OrchECDetails['awsTags'] and  tag['Value'] in OrchECDetails['awsTags']:
        #                     assert_true(True,"Tags %s %s found" % (tag['Key'],tag['Value']))
        #                 else:
        #                     assert_true(False, "Tags %s %s not found" % (tag['Key'], tag['Value']))
        #
        #             for interface in instanceinfoDetails[i]['NetworkInterfaces']:
        #                 if 'wan0SecurityGroup'in interface['Groups'][0]['GroupName']:
        #                     assert_equal(interface['PrivateIpAddress'],orchInstance['wan0PrivateIp'].split('/')[0])
        #                     assert_equal(interface['Association']['PublicIp'],orchInstance['wan0PublicIp'])
        #                     assert_equal(interface['MacAddress'],orchInstance['wan0MacAddress'])
        #                 elif 'mgmt0SecurityGroup' in interface['Groups'][0]['GroupName']:
        #                     assert_equal(interface['PrivateIpAddress'],orchInstance['mgmt0PrivateIp'].split('/')[0])
        #                     assert_equal(interface['Association']['PublicIp'],orchInstance['mgmt0PublicIp'])
        #                     assert_equal(interface['MacAddress'],orchInstance['mgmt0MacAddress'])
        #                 elif 'lan0SecurityGroup' in interface['Groups'][0]['GroupName']:
        #                     assert_equal(interface['PrivateIpAddress'],orchInstance['lan0PrivateIp'].split('/')[0])
        #                     assert_equal(interface['MacAddress'],orchInstance['lan0MacAddress'])
        #                 else:
        #                     assert_true(False, "Interface not found")
        #             OrchinstanceInfo.remove(orchInstance)
        #             break



    def changeSG(self,name):

        groups = self.ec2client1.describe_security_groups()

        for group in groups['SecurityGroups']:
            if name in group['GroupName']:
                if ('mgmt0SecurityGroup' in group['GroupName']):
                    GroupId = group['GroupId']
                    break
        #     for rule in group.rules:

        sg_rules_list = [
            {'IpProtocol': 'tcp',
             'FromPort': 443,
             'ToPort': 443,
             'IpRanges': [{'CidrIp': ('0.0.0.0/0')}]},
            {'IpProtocol': 'tcp',
             'FromPort': 22,
             'ToPort': 22,
             'IpRanges': [{'CidrIp': ('0.0.0.0/0')}]}
        ]


        response = self.ec2client1.authorize_security_group_ingress(GroupId=GroupId,IpPermissions=sg_rules_list)


    def removeAppliancesFromOrch(self,nepks):
        deleteGmsRestSession(GmsRestURL.APPLIANCE_NEPK % nepks)
        time.sleep(10)



    def changespPortal(self,hostname,username,key_filename):

        vm_ssh_client = self.ssh_login(hostname=hostname, username=username, key_filename=key_filename)
        if not vm_ssh_client:
            error_message = "Unable to establish ssh connection with Applinace IP: %s\n" % hostname
            assert_true(False, error_message)

        chan = vm_ssh_client.invoke_shell()
        chan.send("en\n")
        chan.send("config t\n")
        buf = ""
        pattern = re.compile("ecorg-?.*(config)?#")

        while not pattern.search(buf):
            output = chan.recv(9999).decode("utf-8")
            buf = buf + output
            self.step.genInfo(buf)

        #chan.send("internal set modify - /cn/tunneld/portal/config/host value string portal.example.com\n")
        chan.send("username admin password %s\n" % os.environ.get("APPLIANCE_ADMIN_PASSWORD", "<set-appliance-admin-password>"))
        time.sleep(5)
        app_sess = {
            "name": 'ecorg',
            "mgmt_addr": hostname,
            "login": username,
            "password": "<set-appliance-admin-password>"
        }
        portal_config = {
            'primaryIp': "portal.example.com",
            'primaryPort': 443,
            'helpEnabled': False
        }
        response = appliancePostBySp(RestURL.SPPORTAL_CONFIG, portal_config, app_sess)
        self.step.genInfo(f"{response} \n")
        buf = ""
        while not pattern.search(buf):
            output = chan.recv(9999).decode("utf-8")
            buf = buf + output
            self.step.genInfo(buf)


        chan.send("write mem\n")
        buf = ""
        while not pattern.search(buf):
            output = chan.recv(9999).decode("utf-8")
            buf = buf + output
            self.step.genInfo(buf)
        self.ssh_logout(vm_ssh_client)
        time.sleep(10)


    def changeSPPortal_restApi(self):
        self.step.genStep("Changing SP portal using Rest API")
        data = {
            "host": "portal.example.com",
            "port": 443,
            "protocol": "https"
        }
        putGmsRestSession(GmsRestURL.APPLIANCE_SP_PORTAL, data)
        time.sleep(10)

    def discoverAppliance(self,site):
        self.step.genStep("Verify appliance %s is discovered." %site)
        flag = False
        for i in range(10):
            self.step.genInfo("Loop #%s." % (i+1))
            discoveredDevice = getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED)
            deniedDevice = getGmsRestSession(GmsRestURL.APPLIANCE_DENIED)
            for discover in discoveredDevice:
                if site in discover['applianceInfo']['site']:
                    flag = True
                    self.apps = discover
                    break
                else:
                    self.step.genInfo("Wait for 15 seconds to ensure the appliance is discovered.")
                    time.sleep(10)
            if flag == False:
                for denied in deniedDevice:
                    if site in discover['applianceInfo']['site']:
                        flag = True
                        self.apps = denied
                        break
                    else:
                        self.step.genInfo("Wait for 15 seconds to ensure the appliance is denied list.")
                        time.sleep(10)
            if flag == True:
                self.step.genInfo("Device Discovered %s" %site)
                break
        assert_true(flag)

    def approveAppliance(self):
        self.step.genStep("Approve appliance")
        time.sleep(60)
        self.approve_id = self.apps['id']
        self.network_id = "1.Network"
        flag = False

        postGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED_APPROVE_ID % self.approve_id, {'id': '1.Network'})
        time.sleep(120)

        self.approve_app = {"hostName": self.apps['applianceInfo']['hostname'],
                            "serial": self.apps['applianceInfo']['serial'],
                            "networkRole": 0,
                            "userName": "admin",
                            "IP": self.apps['applianceInfo']['ip'],
                            "groupId": self.network_id,
                            "latitude": None,
                            "longitude": None,
                            "webProtocolType": 3,
                            "softwareVersion": self.apps['applianceInfo']['softwareVersion'],
                            "model": "EC-V",
                            "approve": True}
        # for i in range(0, 20):
        #     if flag == False:
        #         self.step.genStep("Fetch NEPK ID for appliance to which Template is applied")
        #         self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        #         for appliance in self.appliances:
        #             if self.apps['applianceInfo']['ip'] in appliance["ip"]:
        #                 flag = True
        #                 self.nepks = appliance['id']
        #                 break
        #     else:
        #         break

        gms_rest = GmsRest()
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        nepks = [x['nePk'] for x in appliances]
        logger.info(nepks)

        self.nepks = nepks[-1]
        logger.info(self.nepks)

        #postGmsRestSession(GmsRestURL.APPLIANCE_NEPK % self.nepks, self.approve_app)
        #postGmsRestSession(GmsRestURL.APPLIANCE_CHANGEGROUP_ID % self.network_id, {"ids": [self.nepks]})
        postGmsRestSession(GmsRestURL.GMS_APPLIANCEWIZARD_APPLY_ID % self.nepks, {
            "preconfigId": "",
            "wizardData": {
                "applianceExtraInfo": {
                    "location": {
                        "address": "",
                        "address2": "",
                        "city": "",
                        "state": "",
                        "zipCode": "",
                        "country": ""
                    },
                    "contact": {
                        "name": "",
                        "email": ""
                    },
                    "overlaySettings": {
                        "ipsecUdpPort": "12000",
                        "isUserDefinedIPSecUDPPort": False
                    }
                },
                "coordinates": {
                    "latitude": None,
                    "longitude": None
                },
                "overlayRegion": 0,
                "password": {
                    "password": "<set-appliance-admin-password>"
                },
                "subnets": {
                    "options": {
                        "auto_subnet": {
                            "self": True,
                            "add_local_lan": False,
                            "add_local_wan": False
                        }
                    },
                    "data": {
                        "prefix": {}
                    }
                },
                "overlays": [],
                "templates": [],
                "loopback": {}
            }
        })
        # postGmsRestSession(GmsRestURL.GMS_APPLIANCEWIZARD_APPLY_ID % self.nepks, {
        #     "wizardData": {"password": {"password": "<set-appliance-admin-password>"},
        #                    "hostname": {"hostname": self.apps['applianceInfo']['hostname']}}})
        time.sleep(30)
        self.step.genInfo("Sleep for 1 minute")
        time.sleep(60)
        return self.nepks



    def getAzureToken(self):
        try:
            # authorize with azure
            url = "https://login.windows.net/" + self.tenant_id + "/oauth2/token"
            logger.info("Get token from azure Rest. URL:%s" % (url))
            headers = {'Content-Type': 'application/x-www-form-urlencoded'}
            post_data = "resource=https%3A%2F%2Fmanagement.core.windows.net%2F&client_id=" + self.client_id + "&grant_type=client_credentials&client_secret=" + self.client_secret
            post_data = post_data.encode("utf-8")
            logger.info(post_data)
            req = urllib.request.Request(url, post_data, headers)
            response = urllib.request.urlopen(req)
            if response:
                data=response.read()
                results = json.loads(data)
                logger.info("Token recieved")
                return results["access_token"]
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


    def _getmgmtip(self):
        self.step.genInfo("Fetching public IP attached to Ecorg VM")
        vm = "sp-automated-" + self.name + "-instance-1-vm"
        vm_mgmt_ip = vm[:-2] + "mgmt0pubip"
        return vm_mgmt_ip

    def _getwanip(self):
        self.step.genInfo("Fetching public IP attached to Ecorg VM")
        vm = "sp-automated-" + self.name + "-instance-1-vm"
        vm_wan_ip = vm[:-2] + "wan0pubip"
        return vm_wan_ip

    def _getmgmtinf(self):
        self.step.genInfo("Fetching public IP attached to Ecorg VM")
        vm = "sp-automated-"+self.name+"-instance-1-vm"
        vm_mgmt = vm[:-2] + "mgmt0inf"
        return vm_mgmt

    def _getwaninf(self):
        self.step.genInfo("Fetching public IP attached to Ecorg VM")
        vm = "sp-automated-"+self.name+"-instance-1-vm"
        vm_wan = vm[:-2] + "wan0inf"
        return vm_wan

    def _getlaninf(self):
        self.step.genInfo("Fetching public IP attached to Ecorg VM")
        vm = "sp-automated-"+self.name+"-instance-1-vm"
        vm_lan = vm[:-2] + "lan0inf"
        return vm_lan


    def azure_get_vm_interface_publicip(self, vm_name):
        self.step.genInfo("Fetching public IP attached to Ecorg VM")
        assert vm_name is not None, "name can't be None"
        resource = "publicIPAddresses/" + vm_name
        url = self.azure_base_network_url + resource + "?api-version=" + self.app_version
        #print(url)
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, headers=headers)
        logger.info(url)
        response = urllib.request.urlopen(req)
        results = json.loads(response.read())
        vm_public_ip = results['properties']['ipAddress']
        self.step.genInfo(str(vm_public_ip))
        return vm_public_ip

    def azure_get_vm_interface_privateip(self, vm_name):
        self.step.genInfo("Fetching NIC attached to Ecorg VM")
        assert vm_name is not None, "name can't be None"
        resource = "networkInterfaces/" + vm_name
        url = self.azure_base_network_url + resource + "?api-version=" + self.app_version
        # url="https://portal.azure.com/#@<redacted-domain>/resource/subscriptions/9512788d-90b2-42d7-aa25-f172e4969c82/resourceGroups/SP-SRath/providers/Microsoft.Network/networkInterfaces/sp-automated-a2-instance-1-wan0inf/"
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, headers=headers)
        response = urllib.request.urlopen(req)
        results = json.loads(response.read())
        vm_mac_id = results['properties']['macAddress']
        vm_private_ip = results['properties']['ipConfigurations'][0]['properties']['privateIPAddress'] + "/28"
        self.step.genInfo(str(vm_mac_id))
        self.step.genInfo(str(vm_private_ip))
        return vm_mac_id, vm_private_ip

    def azure_get_vm_interface_subnet(self, vm_name):
        vm_name=self.vm_name
        # self.step.genInfo("Fetching NIC attached to Ecorg VM")
        assert vm_name is not None, "name can't be None"
        resource = "virtualMachines/" + vm_name
        url = self.azure_base_compute_url + resource + "?api-version=" + self.app_version
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, headers=headers)
        response = urllib.request.urlopen(req)
        results = json.loads(response.read())
        vm_subnet = results['tags']
        #self.step.genInfo("Azure instances subnet ip %s" %str(vm_subnet))

        return vm_subnet

    def azure_get_vm_tag(self):
        self.step.genStep("Fetching tags attached to Ecorg VM")
        vm_name=self.vm_name
        vm_name = str(vm_name)
        logger.info(vm_name)

        assert vm_name is not None, "name can't be None"
        resource = "virtualMachines/" + vm_name
        url = self.azure_base_compute_url + resource + "?api-version=" + self.app_version
        logger.info(url)

        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, headers=headers)
        response = urllib.request.urlopen(req)
        results = json.loads(response.read())
        vm_tag = results['tags']['tag']
        #self.step.genInfo("Azure vm tag attached to ecorg vm %s" %str(vm_tag))

        return vm_tag

    def verifyiplists(self):
        self.step.genStep('Fetch ip lists from orchestrator ')
        orchip = getGmsRestSession(GmsRestURL.AZURE_DEPLOY_VEDGE_CONNECT)
        orchip_list=list(orchip[0]['instances'][0].values())
        orchip_list=list((set(orchip_list)))
        return orchip_list


    def approve_azureappliances(self):
        pubip = []
        vm = self.vm_name
        publiciplist = [self._getmgmtip()]
        for i in range(0, len(publiciplist)):
            pubip.append(self.azure_get_vm_interface_publicip(publiciplist[i]))
        self.step.genInfo("Azure instances public ip list %s" % str(pubip))
        return pubip

    def create_sshsecuritygrp(self,name="added_ssh_rule"):
        self.step.genInfo("Post request to add  ssh inbound rule")
        mgmt_name=self.vm_name
        mgmt_name=mgmt_name.replace('vm','mgmt0sg')
        resource = "networkSecurityGroups/"+mgmt_name+"/securityRules/"+name
        url = self.azure_base_network_url + resource + "?api-version=" + self.app_version
        print(url)
        data={
            "name": name,
            "id": "/subscriptions/" + self.sub_id + "/resourceGroups/" + self.rgroup + "/providers/Microsoft.Network/networkSecurityGroups/" + mgmt_name + "/securityRules/" + name,
            "etag": "",
            "type": "Microsoft.Network/networkSecurityGroups/securityRules",
            "properties":
                {

                    "protocol": "TCP",
                    "sourcePortRange": "*",
                    "destinationPortRange": "22",
                    "sourceAddressPrefix": "*",
                    "destinationAddressPrefix": "*",
                    "access": "Allow",
                    "priority": 150,
                    "direction": "Inbound",
                    "sourcePortRanges": [],
                    "destinationPortRanges": [],
                    "sourceAddressPrefixes": [],
                    "destinationAddressPrefixes": []
                }
        }
        #data = json.dumps(data)
        data = json.dumps(data).encode("utf-8")

        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, data, headers=headers)
        req.get_method = lambda: 'PUT'
        response = urllib.request.urlopen(req)

        time.sleep(60)
        self.step.genInfo(" ssh security rule added")

    def create_https_securitygrp(self, name="added_https_rule"):
            self.step.genInfo("Post request to add https inbound rule")
            mgmt_name = self.vm_name
            mgmt_name = mgmt_name.replace('vm', 'mgmt0sg')
            self.step.genInfo(mgmt_name)
            resource = "networkSecurityGroups/" + mgmt_name + "/securityRules/" + name
            url = self.azure_base_network_url + resource + "?api-version=" + self.app_version
            #print(url)
            data ={
                "name": name,
                "id": "/subscriptions/"+self.sub_id+"/resourceGroups/"+self.rgroup+"/providers/Microsoft.Network/networkSecurityGroups/"+mgmt_name+"/securityRules/"+name,
                "etag": "",
                "type": "Microsoft.Network/networkSecurityGroups/securityRules",
                "properties": {
                    "protocol": "TCP",
                    "sourcePortRange": "*",
                    "destinationPortRange": "443",
                    "sourceAddressPrefix": "*",
                    "destinationAddressPrefix": "*",
                    "access": "Allow",
                    "priority": 160,
                    "direction": "Inbound",
                    "sourcePortRanges": [],
                    "destinationPortRanges": [],
                    "sourceAddressPrefixes": [],
                    "destinationAddressPrefixes": []
                }
            }



            data = json.dumps(data).encode("utf-8")

            token = self.getAzureToken()
            headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
            req = urllib.request.Request(url, data, headers=headers)
            req.get_method = lambda: 'PUT'
            response = urllib.request.urlopen(req)

            time.sleep(60)
            self.step.genInfo(" https security rule added")

    def download_vm_image(self, image_url=None):
        self.step.genStep("Download VM latest build")
        if image_url is None:
            branch = os.environ['VXOA_BRANCH']
            latest_build = New_appliancehelper.getLatestImageVersion(branch)
            image_url = ("http://" + lab_credentials.get('ip_2170') + "/builds/latest/image-") + latest_build + ".img"
        self.step.genStep("Downloading build image from %s" % image_url)
        image_name = image_url.split("/")[-1]
        print((os.getcwd()))
        print((os.path.abspath(os.getcwd())))
        os.system("curl %s -o %s" % (image_url, image_name))
        self.step.genInfo("Build image downloaded")

    def connect_vm(self, vm_name=None, vm_ip=None, user='admin', ssh_private_key=None):
        self.step.genStep("Verifying Azure Ecorg VM ssh connection")
        if ssh_private_key is None:
            ssh_private_key = self.azurevm_key
        if vm_ip is None:
            assert vm_name is not None, "vm_name can't be None"
            vm_ip = self.approve_azureappliances()
        vm_sess = {'mgmt_addr': vm_ip}
        try:
            app_obj = Appliance(session=vm_sess, user=user, ssh_private_key=ssh_private_key)
            self.step.genInfo("Azure Ecorg VM ssh connection verified.")
            return app_obj
        except:
            self.step.genInfo("Could not connect to Ecorg Azure VM")
            return "Not connected"


    def upgrade_vm_image(self, vm_name=None, image_name=None, wait_time=300, sleep_time=30):
        if image_name is None:
            branch = os.environ['VXOA_BRANCH']
            latest_build = New_appliancehelper.getLatestImageVersion(branch)
            image_url = ("http://" + lab_credentials.get('ip_2170') + "/builds/latest/image-") + latest_build + ".img"
            image_name = image_url.split("/")[-1]
            image_name_path= os.path.abspath(os.getcwd())+"/" + image_name
        self.step.genStep("Upgrading Azure Ecorg VM image to %s" % image_name)
        assert vm_name is not None, "vm_name can't be None"
        vm_ip = self.approve_azureappliances()
        os.system("scp -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no -i %s %s admin@%s:/var/opt/tms/images/" % (self.azurevm_key, image_name_path, vm_ip))
        app_session = self.connect_vm(vm_ip=vm_ip, user='admin')
        app_session.execute("username admin password <set-appliance-admin-password>")
        app_session.execute("write memory")
        resp = app_session.execute(("image install scp://admin:<set-appliance-admin-password>@" + lab_credentials.get('ip_2727') + "/var/opt/tms/images/") + image_name)
        logger.info(str(resp))
        count = 0
        while count < wait_time:
            resp = app_session.execute("show image status")
            logger.info(str(resp))
            if "The image file is not found" in resp or "FAIL:" in resp:
                logger.info("Unable to find image file at url: " + image_name)
                break
            if "Installed the boot image successfully" in resp:
                time.sleep(10)
                self.step.genInfo("Image upgradation successful.")
                self.step.genInfo("Rebooting the appliance.")
                app_session.execute("boot system next")
                app_session.execute("write memory")
                app_session.execute_async('reboot')
                time.sleep(300)
                return True
            else:
                self.step.genInfo("Waiting for the message 'Installed the boot image successfully'")
                time.sleep(sleep_time)
                count = count + sleep_time
        logger.info("Upgrade failed for Azure Ecorg VM image to %s" % image_url)
        return False

    def create_WANInterface(self, name="WAN-1", region="eastus"):
        self.step.genStep("Creating WAN Network Interface")
        vnet=self.vnet
        wannsg=self.vm_name
        wan_nsg=wannsg.replace('vm','wan0sg')

        resource = "networkInterfaces/" + name
        url = self.azure_base_network_url + resource + "?api-version=" + self.app_version
        data = {

                "name": name,
                "id": self.azure_base_id+resource,
                "etag": "",
                "location": region,
                "tags": {},
                "properties": {

                    "ipConfigurations": [
                        {
                            "name": "ipconfig1",
                            "id": self.azure_base_id+resource+"/ipConfigurations/ipconfig1",
                            "etag": "",
                            "type": "Microsoft.Network/networkInterfaces/ipConfigurations",
                            "properties": {
                                "privateIPAddress": "",
                                "privateIPAllocationMethod": "Dynamic",
                                "subnet": {
                                    "id": self.azure_base_id+"virtualNetworks/"+vnet+"/subnets/WAN1-subnet"
                                },
                                "primary": True,
                                "privateIPAddressVersion": "IPv4"
                            }
                        }
                    ],
                    "dnsSettings": {
                        "dnsServers": [],
                        "appliedDnsServers": [],
                        "internalDomainNameSuffix": "g40ybbyaywwulplcmfyxgegwkg.bx.internal.cloudapp.net"
                    },
                    "macAddress": "",
                    "enableAcceleratedNetworking": True,
                    "vnetEncryptionSupported": False,
                    "enableIPForwarding": False,
                    "networkSecurityGroup": {
                        "id": self.azure_base_id+"networkSecurityGroups/"+wan_nsg
                    },
                    "primary": True,
                    "virtualMachine": {
                        "id": "/subscriptions/"+self.sub_id+"/resourceGroups/"+self.rgroup+"/providers/Microsoft.Compute/virtualMachines/"+self.vm_name
                    },
                    "hostedWorkloads": [],
                    "tapConfigurations": [],
                    "nicType": "Standard"
                },
                "type": "Microsoft.Network/networkInterfaces"


        }
        data = json.dumps(data).encode("utf-8")
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}

        req = urllib.request.Request(url, data, headers=headers)
        req.get_method = lambda: 'PUT'
        response = urllib.request.urlopen(req)
        results = json.loads(response.read())

        #assert response.getcode() == 201, "Network Interface provisioning failed"
        #assert results['properties']['provisioningState'] == 'Updating', "Network Interface provisioning failed"
        time.sleep(60)
        self.step.genInfo(" WAN Network Interface created.")

    def deallocate_vm(self):
        name=self.vm_name
        self.step.genInfo("Deallocating VM")
        resource ="virtualMachines/" + name+"/deallocate"
        url = self.azure_base_compute_url + resource + "?api-version=" + self.app_version

        #data = json.dumps(data)
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, headers=headers)
        req.get_method = lambda: 'POST'
        response = urllib.request.urlopen(req)
        time.sleep(60)
        self.step.genInfo("VM is deallocated ")

    def add_interfaceto_vm(self):
        name=self.vm_name
        self.step.genInfo("Fetching vm details")
        # assert vm_name is not None, "name can't be None"
        wan={'id': '/subscriptions/9512788d-90b2-42d7-aa25-f172e4969c82/resourceGroups/SQA-ChinaTeam/providers/Microsoft.Network/networkInterfaces/WAN-1',
                'properties': {'primary': False}}
        resource = "virtualMachines/"+name
        url = self.azure_base_compute_url + resource + "?api-version=" + self.app_version

        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, headers=headers)
        response = urllib.request.urlopen(req)
        results = json.loads(response.read())
        #logger.info(results)
        results['properties']["networkProfile"]['networkInterfaces'].append(wan)
        time.sleep(100)
        #return results
        #post_data = json.dumps(results)
        post_data = json.dumps(results).encode("utf-8")
        token = self.getAzureToken()
        #self.step.genInfo("Post Data: " + str(post_data))
        req = urllib.request.Request(url, post_data, headers=headers)
        req.get_method = lambda: 'PUT'
        response = urllib.request.urlopen(req)
        results = json.loads(response.read())
        time.sleep(60)
        self.step.genInfo(" VM updated")


    def detach_interfaceto_vm(self):
        name=self.vm_name
        self.step.genInfo("Fetching vm details and detaching WAN 1 interface")

        resource = "virtualMachines/"+name
        url = self.azure_base_compute_url + resource + "?api-version=" + self.app_version
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, headers=headers)
        response = urllib.request.urlopen(req)
        results = json.loads(response.read())
        #logger.info(results)
        results['properties']["networkProfile"]['networkInterfaces'].pop()
        time.sleep(100)
        #return result
        #post_data = json.dumps(results)
        post_data = json.dumps(results).encode("utf-8")
        token = self.getAzureToken()
        req = urllib.request.Request(url, post_data, headers=headers)
        req.get_method = lambda: 'PUT'
        response = urllib.request.urlopen(req)
        results = json.loads(response.read())
        time.sleep(60)
        self.step.genInfo(" Interfence Detached")


    def start_vm(self):
        name=self.vm_name
        self.step.genInfo("Starting VM")
        resource ="virtualMachines/" + name+"/start"
        url = self.azure_base_compute_url + resource + "?api-version=" + self.app_version

        #data = json.dumps(data)
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, headers=headers)
        req.get_method = lambda: 'POST'
        response = urllib.request.urlopen(req)
        time.sleep(60)
        self.step.genInfo("VM is started ")

    def create_subnet_grp(self, name="WAN1-subnet"):
        vnet=self.vnet
        self.step.genInfo("Creating Subnet")
        address=self.address

        resource = "virtualNetworks/" + vnet + "/subnets/" + name
        url = self.azure_base_network_url + resource + "?api-version=" + self.app_version
        data = {

            "name": name,
            "id": self.azure_base_id + resource,
            "etag": "",
            "properties": {

                "addressPrefix": address,
                "serviceEndpoints": [],
                "delegations": [],
                "privateEndpointNetworkPolicies": "Enabled",
                "privateLinkServiceNetworkPolicies": "Enabled"
            },
            "type": "Microsoft.Network/virtualNetworks/subnets"

        }
        data = json.dumps(data).encode("utf-8")

        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, data, headers=headers)
        req.get_method = lambda: 'PUT'
        response = urllib.request.urlopen(req)

        time.sleep(60)
        self.step.genInfo(" subnet added")




    def WAN1_interfaces(self):
        publicIP=self.approve_azureappliances()
        vm_ssh_client = self.ssh_login(hostname=publicIP[0], username='admin', key_filename=self.azurevm_key)
        wanMacadd=self.azure_get_WAN1_interface_macaddress()
        if not vm_ssh_client:
            error_message = "Unable to establish ssh connection with Applinace IP: \n"
            assert_true(False, error_message)
        chan = vm_ssh_client.invoke_shell()
        chan.send("en\n")
        chan.send("conf t\n")
        buf = ""
        while "(config) #" not in buf:
            output = chan.recv(9999).decode("utf-8")
            buf = buf + output
            self.step.genInfo(buf)

        self.step.genInfo(buf)
        chan.send("interface wan1 mac address %s\n" % wanMacadd)
        buf = ""
        while "(config) #" not in buf:
            output = chan.recv(9999).decode("utf-8")
            buf = buf + output
            self.step.genInfo(buf)

        self.step.genInfo(buf)
        chan.send("wr mem\n")
        buf = ""
        while "(config) #" not in buf:
            output = chan.recv(9999).decode("utf-8")
            buf = buf + output
            self.step.genInfo(buf)

        chan.send("reboot noconfirm\n")
        buf = ""
        # while "(config) #" not in buf:

        # output = chan.recv(9999).decode("utf-8")
        # buf = buf + output
        # logger.debug(buf)
        while "Rebooting - This may take some time" not in buf and "System shutdown initiated -- logging off" not in buf:
            output = chan.recv(9999).decode("utf-8")
            buf = buf + output
            self.step.genInfo(buf)
            time.sleep(100)
        self.step.genInfo(buf)



    def azure_get_WAN1_interface_macaddress(self, name="WAN-1"):
        self.step.genInfo("Fetching MAC address")

        resource = "networkInterfaces/" + name
        url = self.azure_base_network_url + resource + "?api-version=" + self.app_version
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, headers=headers)
        response = urllib.request.urlopen(req)
        results = json.loads(response.read())
        mac_add = results["properties"]["macAddress"].replace("-",":")
        #self.step.genInfo(str(mac_add))
        return mac_add

    def delete_WAN1interface(self, name="WAN-1"):
        self.step.genStep("Deleting WAN1 interface")

        resource = "networkInterfaces/" + name
        url = self.azure_base_network_url + resource + "?api-version=" + self.app_version
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, headers=headers)
        req.get_method = lambda: 'DELETE'
        response = urllib.request.urlopen(req)
        time.sleep(60)
        self.step.genInfo("WAN 1 interface  deleted.")

    def delete_WAN1subnet(self, name="WAN1-subnet" ):
        vnet=self.vnet
        self.step.genStep("Deleting WAN1 subnet")
        resource = "virtualNetworks/" + vnet + "/subnets/" + name
        url = self.azure_base_network_url + resource + "?api-version=" + self.app_version
        token = self.getAzureToken()
        headers = {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'}
        req = urllib.request.Request(url, headers=headers)
        req.get_method = lambda: 'DELETE'
        response = urllib.request.urlopen(req)
        time.sleep(60)
        self.step.genInfo("WAN 1 subnet  deleted.")




    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.traffic_src_sess:
                src_sess.close()
            for dst_sess in self.traffic_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning