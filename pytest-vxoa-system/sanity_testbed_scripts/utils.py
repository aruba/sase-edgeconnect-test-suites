__author__ = 'zchen'

import logging
import atexit
import time
import urllib
import os
from urllib.request import urlopen
from pyVmomi import vim, vmodl
from pyVim.connect import SmartConnect, Disconnect, SmartConnectNoSSL
import ssl

s=ssl.SSLContext(ssl.PROTOCOL_SSLv23) # For VC 6.5/6.0 s=ssl.SSLContext(ssl.PROTOCOL_TLSv1)
s=ssl.SSLContext(ssl.PROTOCOL_TLSv1)
s.verify_mode=ssl.CERT_NONE

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Constants
GMS_ROOT_USER = 'root'
GMS_ROOT_PWD = os.environ.get('GMS_ROOT_PASSWORD', '<set-gms-root-password>')


class PowerOffFail(Exception):
    pass


class ExportVMFail(Exception):
    def __init__(self, message=None):
        if message is None:
            message = 'Export VM failed'
        super(ExportVMFail, self).__init__(message)


class ProcessNotFinished(Exception):
    def __init__(self, pid):
        message = 'Process %s in guest os has not finished before timeout' % pid
        super(ProcessNotFinished, self).__init__(message)


class ToolsNotExists(Exception):
    def __init__(self, message=None):
        if not message:
            message = 'VMWare Guest OS Tools Does Not Exist in VM'
        super(ToolsNotExists, self).__init__(message)


def get_obj(content, vim_type, name):
    """ Get Object

    :param content:
    :param vim_type:
    :param name:
    :return:
    """

    obj = None

    container = content.viewManager.CreateContainerView(content.rootFolder, vim_type, True)

    for c in container.view:
        if name:
            if c.name == name:
                obj = c
                break
        else:
            obj = c
            break

    return obj

def wait_for_task(task):
    """ Wait for a task to finish

    :param task:
    :return:
    """

    done = False
    while not done:
        if task.info.state == 'success':
            return task.info.result

        if task.info.state == 'error':
            done = True


def get_vm(connection, name, data_center=None):
    content = connection.RetrieveContent()

    for child in content.rootFolder.childEntity:
        if hasattr(child, 'vmFolder') and ((not data_center) or (child.name == data_center)):
            datacenter = child
            vmFolder = datacenter.vmFolder
            for vm in vmFolder.childEntity:
                if vm.name == name:
                    return vm, vmFolder, datacenter

            return None, vmFolder, datacenter

    return None, None, None


def vm_is_ready(connection, vm_name, data_center):
    counter = 0
    vm = None
    while True:
        vm, vmFolder, datacenter = get_vm(connection, name=vm_name, data_center=data_center)
        tools_status = vm.guest.toolsStatus
        if tools_status == 'toolsOk' or tools_status == 'toolsOld':
            return
        else:
            if counter > 300:
                raise ToolsNotExists
            time.sleep(10)
            counter += 10

    return vm


def get_vm_ip_addr(vm, wait_for_dhcp=True):
        if vm is None:
            return None
        # in case vm has just been powered on, it will not have a mgmt ip yet. let
        # us wait here for a few minutes for the vm to boot up and get an ip for
        # mgmt0
        count = 0
        while count < 300:
            if vm.summary.guest.ipAddress is None:
                if wait_for_dhcp:
                    time.sleep(1)
                    count += 1
                else:
                    break
            else:
                break

        return vm.summary.guest.ipAddress


def wait_for_shutdown(connection, vm_name, data_center, timeout=600):
    counter = 0
    while True:
        vm, vmFolder, datacenter = get_vm(connection, name=vm_name, data_center=data_center)
        if vm.guest.guestState != 'notRunning':
            if counter > timeout:
                raise PowerOffFail
            counter += 5
            time.sleep(5)
        else:
            return


def wait_for_vsphere_task(task, actionname='Job'):
        """
        Waits and provides updates on a vSphere task. Vcenter task wait requires different vmware api
        """
        while task.info.state == vim.TaskInfo.State.running:
            time.sleep(2)

        if task.info.state == vim.TaskInfo.State.success:
            if task.info.result is not None:
                out = '%s completed successfully, result: %s' % (actionname, task.info.result)
                logger.info(out)
            else:
                out = '%s completed successfully.' % actionname
                logger.info(out)
        else:
            out = '%s did not complete successfully: %s' % (actionname, task.info.error)
            logger.info(out)
            raise task.info.error

        return task.info.result


def delete_vm(vm):
        logger.info("Deleting vm")
        task = vm.Destroy_Task()
        wait_for_vsphere_task(task, "Delete VM")


def power_off(vm):
        if vm is None:
            logger.error("You must pass in a virtual machine to power off")
        else:
            power_state = vm.runtime.powerState
            if power_state == "poweredOn":
                task = vm.PowerOff()
                wait_for_vsphere_task(task)
                logger.info("Virtual machine powered off")
            else:
                logger.info("Virtual machine is already powered off")


def wait_till_process_finishes(connection, vm_name, data_center, pid, timeout=1200, error_ok=False):
    counter = 0
    while True:
        logger.info("Checking if PID {0} exists".format(pid))
        finished = check_process_has_finished_inside_vm(connection, vm_name, data_center=data_center, pids=[pid], error_ok=error_ok)
        if not finished:
            if counter >= timeout:
                raise ProcessNotFinished(pid=pid)

            time.sleep(3)
            counter += 3
        else:
            return


def check_process_has_finished_inside_vm(connection, vm_name, data_center, pids=None, vm_user=GMS_ROOT_USER, vm_user_pwd=GMS_ROOT_PWD, error_ok=False):
    content = connection.RetrieveContent()
    vm, vmFolder, datacenter = get_vm(connection, name=vm_name, data_center=data_center)

    # Check if VMWare guest OS tools is installed
    tools_status = vm.guest.toolsStatus
    if tools_status == 'toolsNotInstalled' or tools_status == 'toolsNotRunning':
        raise ToolsNotExists

    try:
        credentials = vim.vm.guest.NamePasswordAuthentication(username=vm_user, password=vm_user_pwd)
        process_manager = content.guestOperationsManager.processManager
        guest_process_info = process_manager.ListProcessesInGuest(vm, credentials, pids)
        if len(guest_process_info) == 0:
            logger.info("Process {0} is no longer in the process list".format(pids))
            return True
        else:
            for process_info in guest_process_info:
                if hasattr(process_info, 'exitCode') and process_info.exitCode == 0:
                    logger.info("Process {0} exit code 0 - SUCCESS".format(pids))
                    return True

                if hasattr(process_info, 'exitCode') and process_info.exitCode is None:
                    logger.info("Process {0} is running".format(pids))
                    return False

                if hasattr(process_info, 'exitCode') and process_info.exitCode != 0:
                    logger.info("Process {0} exit code {1} - FAILURE".format(pids, process_info.exitCode))
                    if error_ok:
                        return True
                    else:
                        return False


            logger.info("Process {0} is alive and running".format(pids))
            return False
    except IOError as e:
        raise e

def run_command_inside_vm(connection, vm_name, data_center, cmd, args, vm_user=GMS_ROOT_USER, vm_user_pwd=GMS_ROOT_PWD, working_dir='/tmp/'):
    content = connection.RetrieveContent()
    vm, vm_folder, datacenter = get_vm(connection, name=vm_name, data_center=data_center)

    # Check if VMWare guest OS tools is installed
    tools_status = vm.guest.toolsStatus
    if tools_status == 'toolsNotInstalled' or tools_status == 'toolsNotRunning':
        raise ToolsNotExists

    try:
        credentials = vim.vm.guest.NamePasswordAuthentication(username=vm_user, password=vm_user_pwd)
        process_manager = content.guestOperationsManager.processManager
        program_spec = vim.vm.guest.ProcessManager.ProgramSpec(programPath=cmd, arguments=args, workingDirectory=working_dir)
        res = process_manager.StartProgramInGuest(vm, credentials, program_spec)

        logger.info('%s has been started: PID %s' % (cmd, res))

        return res
    except IOError as e:
        raise e


def get_vmdk(connection, vm_name, data_center, target_path):
    vm, vm_folder, datacenter = get_vm(connection, name=vm_name, data_center=data_center)
    http_nfc_lease = vm.ExportVm()

    time.sleep(10)

    try:
        f = urlopen(http_nfc_lease.info.deviceUrl[0].url)
        with open(target_path, 'wb') as local_f:
            while True:
                data = f.read(1024)
                if not data:
                    break
                local_f.write(data)
        #session has a default timeout
        #http_nfc_lease.HttpNfcLeaseComplete()
        return target_path
    except Exception as e:
        logger.error(e.message)
        http_nfc_lease.HttpNfcLeaseAbort()


def clone_vm(connection, template, vm_name, datacenter_name, vm_folder=None, datastore_name=None, cluster_name=None, resource_pool=None, power_on=False):
    """ Clone VM

    :param content:
    :param si:
    :param template:
    :param vm_name:
    :param datacenter_name:
    :param vm_folder:
    :param datastore_name:
    :param cluster_name:
    :param resource_pool:
    :param power_on:
    :return:
    """

    content = connection.RetrieveContent()

    logger.info("Going to clone VM: %s in data center %s on %s" % (vm_name, datacenter_name, vm_folder))

    datacenter = get_obj(content=content, vim_type=[vim.Datacenter], name=datacenter_name)

    if vm_folder:
        destfolder = get_obj(content=content, vim_type=[vim.Folder], name=vm_folder)
    else:
        destfolder = datacenter.vmFolder

    if datastore_name:
        datastore = get_obj(content=content, vim_type=[vim.Datastore], name=datastore_name)
    else:
        datastore = get_obj(content=content, vim_type=[vim.Datastore], name=template.datastore[0].info.name)

    # if None, get the first one
    cluster = get_obj(content, [vim.ClusterComputeResource], cluster_name)

    # set relospec
    relospec = vim.vm.RelocateSpec()
    relospec.datastore = datastore

    if resource_pool:
        relospec.pool = get_obj(content, [vim.ResourcePool], resource_pool)

    clonespec = vim.vm.CloneSpec()
    clonespec.location = relospec
    clonespec.powerOn = power_on

    logger.info("cloning VM...")

    try:
        task = template.CloneVM_Task(folder=destfolder, name=vm_name, spec=clonespec)
        wait_for_task(task)
    except vmodl.MethodFault as e:
        print("Caught vmodl fault : " + e.msg)
        raise SystemExit(-1)


def destroy_vm(connection, vm_name, data_center):
    vm, vm_folder, datacenter = get_vm(connection, name=vm_name, data_center=data_center)

    try:
        task = vm.Destroy_Task()
        wait_for_task(task)
    except vmodl.MethodFault as e:
        raise SystemExit(-1)


def connect_service(esxi_host, user, password, port=None):
    """

    :return:
    """

    if not port:
        port = 443

    service_instance = SmartConnectNoSSL(
        host=esxi_host,
        user=user,
        pwd=password,
        port=port
    )

    atexit.register(Disconnect, service_instance)
    return service_instance