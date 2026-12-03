'''
'''

import atexit
import argparse
import sys
import time
import ssl
import utils
from pyVmomi import vim, vmodl
from pyVim import connect
from pyVim.task import WaitForTask
from pyVim.connect import Disconnect, SmartConnect, GetSi
import os
import logging
import re

# setup logging
logger = logging.getLogger('snapshot_logger')
ch = logging.StreamHandler()
process_id = os.getpid()
formatter = logging.Formatter('[%(process)d] [%(asctime)s] %(filename)s %(levelname)s %(lineno)d >> %(message)s')
ch.setFormatter(formatter)
logger.addHandler(ch)
logger.setLevel(logging.DEBUG)

def get_obj(content, vimtype, name):
    """
     Get the vsphere object associated with a given text name
    """
    obj = None
    container = content.viewManager.CreateContainerView(content.rootFolder, vimtype, True)
    for c in container.view:
        if c.name == name:
            obj = c
            break
    return obj


def list_snapshots_recursively(snapshots):
    snapshot_data = []
    snap_text = ""
    for snapshot in snapshots:
        snap_text = "Name: %s; Description: %s; CreateTime: %s; State: %s" % (
                                        snapshot.name, snapshot.description,
                                        snapshot.createTime, snapshot.state)
        snapshot_data.append(snap_text)
        snapshot_data = snapshot_data + list_snapshots_recursively(
                                        snapshot.childSnapshotList)
    return snapshot_data


def get_snapshots_by_name_recursively(snapshots, snapname):
    snap_obj = []
    for snapshot in snapshots:
        if snapshot.name == snapname:
            snap_obj.append(snapshot)
        else:
            snap_obj = snap_obj + get_snapshots_by_name_recursively(
                                    snapshot.childSnapshotList, snapname)
    return snap_obj


def get_current_snap_obj(snapshots, snapob):
    snap_obj = []
    for snapshot in snapshots:
        if snapshot.snapshot == snapob:
            snap_obj.append(snapshot)
        snap_obj = snap_obj + get_current_snap_obj(
                                snapshot.childSnapshotList, snapob)
    return snap_obj


def main():
    parser = argparse.ArgumentParser(description='Process args')
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('-c', '--create', help="Create snapshot", action='store_true')
    action.add_argument('-l', '--list', help="List snaphots", action='store_true')
    action.add_argument('-r', '--restore', help="Restore snapshot", action='store_true')
    action.add_argument('-x', '--remove', help="Create snapshot", action='store_true')
    action.add_argument('-L', '--list-current', help="List current snapshots", action='store_true')
    parser.add_argument('--esxi-host', help="ESXi host", required=True)
    parser.add_argument('--username', help="ESXi username", required=True)
    parser.add_argument('--password', help="ESXi password", required=True)
    parser.add_argument('-v', '--vm-name', help="VM name")
    parser.add_argument('--ip-address', help="IP address of the VM")
    parser.add_argument('-n', '--snapshot_name', help="Name of the snapshot")
    parser.add_argument('-d', '--description', help="Description of teh snapshot to be created")
    args = parser.parse_args()
    if args.create:
        if not args.snapshot_name:
            logger.error("Snapshot_name argument is required")
            sys.exit(1)
    if args.create and not args.description:
        logger.error("Need to provide a description while creating snapshot")
        sys.exit(1)
    if not args.vm_name and not args.ip_address:
        logger.error("Need to provide either VM name or IP address in order to revert or take snapshot")
        sys.exit(1)
    try:
        si = None
        try:
            logger.info("Trying to connect to ESXi host . . .")
            si = utils.connect_service(args.esxi_host, user=args.username, password=args.password)
        except IOError as e:
            logger.error(e)

        logger.info("Connected to ESXi Host !")

        content = si.RetrieveContent()

        vm_name = ""
        if args.vm_name:
            vm_name = args.vm_name

        if args.ip_address:
            # Get list of all vms
            obj_view = content.viewManager.CreateContainerView(content.rootFolder,
                                                           [vim.VirtualMachine],
                                                           True)
            vm_list = obj_view.view
            obj_view.Destroy()
            ip_address_pattern = re.compile("^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$")
            # Find the VM
            for vm in vm_list:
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
                logger.info(vm.summary.guest.ipAddress)
                if ip_address_pattern.match(vm.summary.guest.ipAddress):
                    ipaddr = vm.summary.guest.ipAddress
                if ipaddr == args.ip_address:
                    vm_name = vm.name
                    break

        if not vm_name:
            logger.error("VM name could not be identified")
            sys.exit(1)

        snapshot_name = args.snapshot_name

        vm = get_obj(content, [vim.VirtualMachine], vm_name)

        if args.create:

            description = args.description
            # Read about dumpMemory : http://pubs.vmware.com/vi3/sdk/ReferenceGuide/vim.VirtualMachine.html#createSnapshot
            dumpMemory = True
            quiesce = False
            logger.info("Trying to create a snapshot")
            WaitForTask(vm.CreateSnapshot(snapshot_name, description, dumpMemory, quiesce))

        elif args.remove:
            if not vm.snapshot:
                logger.info("Couldn't find any snapshots")
                sys.exit(0)
            if not snapshot_name:
                # get the latest snapshot_name
                current_snapref = vm.snapshot.currentSnapshot
                current_snap_obj = get_current_snap_obj(
                            vm.snapshot.rootSnapshotList, current_snapref)
                snapshot_name = current_snap_obj[0].name
            #snapshots = vm.snapshot.rootSnapshotList
            snap_obj = get_snapshots_by_name_recursively(
                            vm.snapshot.rootSnapshotList, snapshot_name)
            logger.info("Trying to remove %s" , snapshot_name)
            if len(snap_obj) == 1:
                snap_obj = snap_obj[0].snapshot
                logger.info("Removing snapshot %s" % snapshot_name)
                WaitForTask(snap_obj.RemoveSnapshot_Task(True))
            else:
                logger.info("Couldn't find any snapshots")

        elif args.restore:
            if not vm.snapshot:
                logger.info("Couldn't find any snapshots")
                sys.exit(0)
            if not snapshot_name:
                # get the latest snapshot_name
                current_snapref = vm.snapshot.currentSnapshot
                current_snap_obj = get_current_snap_obj(
                            vm.snapshot.rootSnapshotList, current_snapref)
                snapshot_name = current_snap_obj[0].name

            snap_obj = get_snapshots_by_name_recursively(
                            vm.snapshot.rootSnapshotList, snapshot_name)
            # if len(snap_obj) is 0; then no snapshots with specified name
            if len(snap_obj) == 1:
                snap_obj = snap_obj[0].snapshot
                logger.info("Reverting to snapshot %s" % snapshot_name)
                WaitForTask(snap_obj.RevertToSnapshot_Task())
            else:
                logger.info("No snapshots found with name: %s on VM: %s" % (
                                                snapshot_name, vm.name))

        elif args.list:
            if not vm.snapshot:
                logger.info("Couldn't find any snapshots")
                sys.exit(0)
            logger.info('Display list of snapshots on virtual machine %s' % vm.name)
            snapshot_paths = list_snapshots_recursively(
                            vm.snapshot.rootSnapshotList)
            for snapshot_path in snapshot_paths:
                logger.info(snapshot_path)

        elif args.list_current:
            if not vm.snapshot:
                logger.info("Couldn't find any snapshots")
                sys.exit(0)
            current_snapref = vm.snapshot.currentSnapshot
            current_snap_obj = get_current_snap_obj(
                            vm.snapshot.rootSnapshotList, current_snapref)
            current_snapshot = "Name: %s; Description: %s; " \
                           "CreateTime: %s; State: %s" % (
                                current_snap_obj[0].name,
                                current_snap_obj[0].description,
                                current_snap_obj[0].createTime,
                                current_snap_obj[0].state)
            logger.info("Virtual machine %s current snapshot is:" % vm.name)
            logger.info(current_snapshot)

    except vmodl.MethodFault as e:
        logger.error("Caught vmodl fault: %s" % e.msg)
        return 1
    except Exception as e:
        if str(e).startswith("'vim.Task'"):
            return 1
        logger.error("Caught exception: %s" % str(e))
        return 1

# Start program
if __name__ == "__main__":
    main()