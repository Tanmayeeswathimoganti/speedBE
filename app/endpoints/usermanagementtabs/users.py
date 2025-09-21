from datetime import datetime, timezone

from fastapi import APIRouter, Header, HTTPException, Query
from sqlalchemy import or_, select, func, delete, tuple_, update
from sqlalchemy.orm import aliased
from collections import defaultdict


from app.database import Session, pwd_context
from app.dependencies import check_authorization
from app.models_definitions.users import Users, CreateUserRequest, UpdateUserRequest, DeleteUsersRequest
from app.models_definitions.roles import Roles
from app.models_definitions.permission import Permissions
from app.models_definitions.teamrolemap import TeamRoleMap
from app.models_definitions.rolePermissionMap import RolePermissionMap
from app.models_definitions.userteamRoleMap import UserTeamRoleMap
from app.models_definitions.team import Team

router = APIRouter()

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def get_user_attr_safe(obj, field: str) -> str:
    val = getattr(obj, field, None)
    return str(val).strip() if val and str(val).strip() else "N/A"

def get_datetime_safe(obj, field: str) -> str:
    val = getattr(obj, field, None)
    return val.isoformat() if val else "N/A"



@router.get("/users")
async def get_all_users(
        page: int = Query(1, ge=1),
        page_size: int = Query(5, ge=1),
        authorization: str = Header(None)
):
    try:
        creator = aliased(Users)
        user_name = await check_authorization(authorization)
        if not user_name:
            raise HTTPException(status_code=401, detail="Unauthorized")

        async with Session() as session:
            skip = (page - 1) * page_size

            # Get logged-in user ID
            user_id_stmt = select(Users.id).where(Users.ldap_id == user_name)
            user_id_result = await session.execute(user_id_stmt)
            logged_in_user_id = user_id_result.scalar_one_or_none()

            if not logged_in_user_id:
                raise HTTPException(status_code=401, detail="User not found")

            # Get role(s) and team(s) of logged-in user
            maintainer_check_stmt = select(TeamRoleMap.role_id, TeamRoleMap.team_id).where(TeamRoleMap.user_id == logged_in_user_id)
            maintainer_check_result = await session.execute(maintainer_check_stmt)
            user_roles_teams = maintainer_check_result.fetchall()

            is_maintainer = any(role_id == 2 for role_id, _ in user_roles_teams)
            allowed_team_ids = {team_id for role_id, team_id in user_roles_teams if role_id == 2}

            if is_maintainer:
                # Get user IDs for users in the same team(s)
                user_filter_stmt = select(TeamRoleMap.user_id).where(TeamRoleMap.team_id.in_(allowed_team_ids))
                user_filter_result = await session.execute(user_filter_stmt)
                filtered_user_ids = list({row[0] for row in user_filter_result.fetchall()})

                if not filtered_user_ids:
                    return {
                        "total": 0,
                        "page": page,
                        "page_size": page_size,
                        "data": []
                    }

                stmt = select(Users,creator.ldap_id.label('updated_by_alias')).outerjoin(creator , Users.updated_by == creator.id).where(Users.id.in_(filtered_user_ids)).order_by(Users.updated_dt.desc()).offset(
                    skip).limit(page_size)
                total_users_stmt = select(func.count()).select_from(Users).where(Users.id.in_(filtered_user_ids))

            else:
                stmt = select(Users,creator.ldap_id.label('updated_by_alias')).outerjoin(creator , Users.updated_by == creator.id).order_by(Users.updated_dt.desc()).offset(skip).limit(page_size)
                total_users_stmt = select(func.count()).select_from(Users)

            result = await session.execute(stmt)
            users = result.all()

            if not users:
                return {
                    "total": 0,
                    "page": page,
                    "page_size": page_size,
                    "data": []
                }

            user_ids = [user.id for user, _ in users]



            # Step 2: Roles
            role_stmt = (
                select(TeamRoleMap.user_id, Roles.role_name)
                .join(Roles, Roles.id == TeamRoleMap.role_id)
                .where(TeamRoleMap.user_id.in_(user_ids), TeamRoleMap.is_deleted == False)
            )
            role_result = await session.execute(role_stmt)
            user_roles = defaultdict(set)
            for user_id, role_name in role_result.fetchall():
                user_roles[user_id].add(role_name)

            # Step 3: Teams
            team_stmt = (
                select(TeamRoleMap.user_id, Team.team_name)
                .join(Team, Team.id == TeamRoleMap.team_id)
                .where(TeamRoleMap.user_id.in_(user_ids), TeamRoleMap.is_deleted == False)
            )
            team_result = await session.execute(team_stmt)
            user_teams = defaultdict(set)
            for user_id, team_name in team_result.fetchall():
                user_teams[user_id].add(team_name)

            # Step 4: Permissions (via roles)
            perm_id_stmt = (
                select(TeamRoleMap.user_id, RolePermissionMap.permission_id)
                .join(RolePermissionMap, RolePermissionMap.role_id == TeamRoleMap.role_id)
                .where(TeamRoleMap.user_id.in_(user_ids), TeamRoleMap.is_deleted == False)
            )
            perm_id_result = await session.execute(perm_id_stmt)
            user_perm_ids = defaultdict(set)
            all_perm_ids = set()
            for user_id, perm_id in perm_id_result.fetchall():
                user_perm_ids[user_id].add(perm_id)
                all_perm_ids.add(perm_id)

            perm_lookup = {}
            if all_perm_ids:
                perm_stmt = select(Permissions.id, Permissions.permission_name).where(Permissions.id.in_(all_perm_ids))
                perm_result = await session.execute(perm_stmt)
                perm_lookup = dict(perm_result.fetchall())

            # Step 5: Build final response
            data = []
            for user, updated_by_alias in users:
                data.append({
                    "userId": user.id,
                    "name": f"{user.first_name} {user.last_name}",
                    "userAlias": user.ldap_id,
                    "description": get_user_attr_safe(user, "description"),
                    "email": user.email,
                    "userRoles": list(user_roles.get(user.id, [])),
                    "userTeams": list(user_teams.get(user.id, [])),
                    "userPermissions": [
                        perm_lookup[pid] for pid in user_perm_ids.get(user.id, []) if pid in perm_lookup
                    ],
                    "status": "active" if user.is_active else "inactive",
                    "updatedAt": user.updated_dt,
                    "createdAt": user.created_dt,
                    "lastLogin": user.last_login,
                    "updatedBy": updated_by_alias
                })

            # Get total user count for pagination metadata
            # total_users_stmt = select(func.count()).select_from(Users)
            total_users_result = await session.execute(total_users_stmt)
            total_users = total_users_result.scalar_one()

            return {
            "total": total_users,
            "page": page,
            "page_size": page_size,
            "data": data
        }
    except Exception as e:
            raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")






@router.get("/users/{user_id}")
async def get_single_user(user_id: int, authorization: str = Header(None)):
    try:
        user_name = await check_authorization(authorization)
        if not user_name:
            raise HTTPException(status_code=401, detail="Unauthorized")
        creator = aliased(Users)
        async with Session() as db:
            # Get user
            stmt = select(Users,creator.ldap_id.label('updated_by_alias')).outerjoin(creator , Users.updated_by == creator.id).where(Users.id == user_id).order_by(Users.updated_dt.desc())
            user_result = await db.execute(stmt)
            user, updated_by_alias = user_result.one_or_none()
            if not user:
                return {}

            # Get roles assigned to user
            role_stmt = (
                select(
                    Roles.id,
                    Roles.role_name,
                    Roles.description,
                    Roles.is_active,
                    TeamRoleMap.updated_dt.label("updated_dt")
                )
                .join(TeamRoleMap, (TeamRoleMap.role_id == Roles.id) & (TeamRoleMap.is_deleted == False))
                .where(TeamRoleMap.user_id == user_id)
            )
            role_result = await db.execute(role_stmt)
            roles_raw = role_result.fetchall()

            # Get permissions per role
            role_ids = [r.id for r in roles_raw]
            perm_map_stmt = (
                select(
                    RolePermissionMap.role_id,
                    Permissions.permission_name
                )
                .join(Permissions, Permissions.id == RolePermissionMap.permission_id)
                .where(RolePermissionMap.role_id.in_(role_ids))
            )
            perm_map_result = await db.execute(perm_map_stmt)
            role_permission_map = {}
            for row in perm_map_result.fetchall():
                role_permission_map.setdefault(row.role_id, []).append(row.permission_name)

            # Build userRoles
            user_roles = []
            seen_role_ids = set()

            for row in roles_raw:
                if row.id not in seen_role_ids:
                    seen_role_ids.add(row.id)
                    user_roles.append({
                    "roleId": row.id,
                    "name": row.role_name,
                    "description": get_user_attr_safe(row, "description"),
                    "status": "active" if getattr(row, "is_active", True) else "inactive",
                    "joinedAt": get_datetime_safe(row, "updated_dt"),
                    "permissionsList": role_permission_map.get(row.id, [])
                })

            # Get teams and their roles
            team_stmt = (
                select(
                    Team.id,
                    Team.team_name,
                    Team.description,
                    Team.is_active,
                    TeamRoleMap.updated_dt.label("updated_dt"),
                    TeamRoleMap.role_id
                )
                .join(Team, Team.id == TeamRoleMap.team_id)
                .where(TeamRoleMap.user_id == user_id, TeamRoleMap.is_deleted == False)
            )
            team_result = await db.execute(team_stmt)
            team_rows = team_result.fetchall()

            team_role_map = {}
            team_joined_map = {}
            team_status_map = {}
            team_name_map = {}
            team_description_map = {}

            for row in team_rows:
                team_role_map.setdefault(row.id, []).append(row.role_id)
                team_joined_map[row.id] = row.updated_dt
                team_status_map[row.id] = "active" if getattr(row, "is_active", True) else "inactive"
                team_name_map[row.id] = row.team_name
                team_description_map[row.id] = row.description or "N/A"

            # Get role ID to name mapping
            role_stmt = select(Roles.id, Roles.role_name)
            role_result = await db.execute(role_stmt)
            role_name_map = {r.id: r.role_name for r in role_result.fetchall()}

            # Build userTeams
            user_teams = []
            for team_id in team_role_map.keys():
                user_teams.append({
                    "teamId": team_id,
                    "name": team_name_map[team_id],
                    "description": team_description_map[team_id],
                    "status": team_status_map[team_id],
                    "joinedAt": team_joined_map[team_id].isoformat() if team_joined_map[team_id] else "N/A",
                    "rolesList": [role_name_map.get(rid, "N/A") for rid in team_role_map[team_id]]
                })

            # Get userPermissions (deduplicated)
            perm_stmt = (
                select(
                    Permissions.id,
                    Permissions.permission_name,
                    Permissions.description,
                    Permissions.category,
                    Permissions.is_active,
                )
                .join(RolePermissionMap, RolePermissionMap.permission_id == Permissions.id)
                .join(TeamRoleMap, (TeamRoleMap.role_id == RolePermissionMap.role_id) & (TeamRoleMap.is_deleted == False))
                .where(TeamRoleMap.user_id == user_id)
            )
            perm_result = await db.execute(perm_stmt)
            seen_perms = set()
            user_permissions = []
            total_active_permissions = 0
            for row in perm_result.fetchall():
                if row.permission_name not in seen_perms:
                    seen_perms.add(row.permission_name)
                    if getattr(row, "is_active", True):
                        total_active_permissions += 1
                    user_permissions.append({
                        "permissionId": row.id,
                        "name": row.permission_name,
                        "description": get_user_attr_safe(row, "description"),
                        "status": "active" if getattr(row, "is_active", True) else "inactive",
                        "category": get_user_attr_safe(row, "category")
                    })

            # Final response
            return {
                "data": {
                    "users": [{
                        "userId": user.id,
                        "name": f"{user.first_name} {user.last_name}".strip() or "N/A",
                        "firstName": user.first_name,
                        "lastName": user.last_name,
                        "userAlias": user.ldap_id or "N/A",
                        "description": user.description or "N/A",
                        "phone": user.phone or "N/A",
                        "email": user.email or "N/A",
                        "employeeId": user.employee_id or "N/A",
                        "location": get_user_attr_safe(user, "location"),
                        "status": "active" if user.is_active else "inactive",
                        "totalActiveTeamsAssignedTo": sum(1 for s in team_status_map.values() if s == "active"),
                        "totalActivePermissionsAssignedTo": total_active_permissions,
                        "userPermissions": user_permissions,
                        "userTeams": user_teams,
                        "userRoles": user_roles,
                        "updatedAt": user.updated_dt,
                        "updatedBy": updated_by_alias
                    }]
                }
            }

    except HTTPException:
            raise
    except Exception as e:
            raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")




@router.post("/users", status_code=200)
async def create_user(payload: CreateUserRequest, authorization: str = Header(None)):
    try:
        # Optional: check who is calling if needed

        creator_alias = await check_authorization(authorization)
        if not creator_alias:
            raise HTTPException(status_code=401, detail="Unauthorized")



        async with Session() as db:
            # Check for duplicate alias or email
            now =  datetime.now(timezone.utc).replace(tzinfo=None)
            conditions = [Users.ldap_id == payload.userAlias]
            creator_stmt = await db.execute(select(Users).where(Users.ldap_id == creator_alias))
            creator_user = creator_stmt.scalar_one_or_none()
            if payload.email:
                conditions.append(Users.email == payload.email)
            duplicate_stmt = select(Users).where(or_(*conditions))
            existing = await db.execute(duplicate_stmt)
            if existing.scalar_one_or_none():
                raise HTTPException(
                    status_code=400,
                    detail="User with this alias or email already exists."
                )

            # Create the user
            user_data = {
                    "ldap_id": payload.userAlias,
                    "first_name": payload.firstName,
                    "last_name": payload.lastName,
                    "email": payload.email,
                    "is_active": True if payload.status == "active" else False,
                    "created_dt": now,
                    "updated_dt": now,
                    "updated_by": creator_user.id
                }
            if payload.password:
                user_data["password"] = hash_password(payload.password)
                
            new_user = Users(**user_data )


            if payload.phoneNumber:
                new_user.phone = payload.phoneNumber
            if payload.employeeId:
                new_user.employee_id = payload.employeeId
            if payload.description:
                new_user.description = payload.description


            db.add(new_user)
            await db.flush()  # To get new_user.id
                        
            # Create user-to-team mappings (without role for now)
            for team_role_data in payload.teamRoleMapping:
                # Access the teamId and the list of roleIds for the current object
                team_id = team_role_data.teamId
                role_ids = team_role_data.roleIds
                 # Validate teams
                team_stmt = select(Team).where(Team.id == team_id)
                team_result = await db.execute(team_stmt)
                valid_teams = team_result.scalar_one_or_none()


                if not valid_teams:
                    raise HTTPException(
                        status_code=400,
                        detail="One or more provided team IDs are invalid."
                    )
               
                # 2. Inner loop: Iterate through each role ID in the list
                for role_id in role_ids:
                    # Create a new TeamRoleMap entry for each unique user-team-role assignment
                    team_map = TeamRoleMap(
                        user_id=new_user.id,
                        team_id=team_id,
                        role_id=role_id,
                        updated_by=creator_user.id,
                        is_deleted=False,
                        joined_dt= func.now(),
                        updated_dt=func.now(),
                    )
                    db.add(team_map)

            await db.commit()

            return {
                "data": {
                    "userId": new_user.id,
                    "firstName": new_user.first_name,
                    "lastName": new_user.last_name,
                    "userAlias": new_user.ldap_id,
                    "email": new_user.email,
                    "phone": new_user.phone or "N/A",
                    "employeeId": new_user.employee_id or "N/A",
                    "description": new_user.description or "N/A",
                    "status": "active" if new_user.is_active else "inactive",
                    "createdAt": new_user.created_dt
                }
            }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")





@router.put("/users", status_code=200)
async def update_user(payload: UpdateUserRequest, authorization: str = Header(None)):
    try:
        # Authorization check
        creator_alias = await check_authorization(authorization)
        if not creator_alias:
            raise HTTPException(status_code=401, detail="Unauthorized")

        async with Session() as db:
            # Validate user existence
            user_stmt = select(Users).where(Users.id == payload.id)
            result = await db.execute(user_stmt)
            user = result.scalar_one_or_none()
            if not user:
                raise HTTPException(status_code=404, detail="User not found")

            # Fetch updater user object
            updater_stmt = select(Users).where(Users.ldap_id == creator_alias)
            updater = await db.execute(updater_stmt)
            creator_user = updater.scalar_one_or_none()
            if not creator_user:
                raise HTTPException(status_code=404, detail="Creator user not found")

                # Check if creator is a Maintainer and restrict assignable teams
            maintainer_stmt = (
                    select(TeamRoleMap.team_id)
                    .join(Roles, Roles.id == TeamRoleMap.role_id)
                    .where(TeamRoleMap.user_id == creator_user.id, Roles.id == 3, TeamRoleMap.is_deleted == False)  # role_id = 3 for Maintainer
                )
            maintainer_result = await db.execute(maintainer_stmt)
            maintainer_team_ids = {row[0] for row in maintainer_result.fetchall()}

            # Update user fields
            if payload.firstName is not None:
                user.first_name = payload.firstName.strip()
            if payload.lastName is not None:
                user.last_name = payload.lastName.strip()
            if payload.userAlias:
                user.ldap_id = payload.userAlias.strip()
            if payload.email is not None:
                user.email = payload.email.strip()
            if payload.status:
                user.is_active = payload.status.lower() == "active"
            user.updated_dt = datetime.now()
            user.updated_by = creator_user.id

            if payload.password:
                user.password = hash_password(payload.password)
            if payload.phoneNumber is not None:
                user.phone = payload.phoneNumber.strip() if payload.phoneNumber else None
            if payload.employeeId is not None:
                user.employee_id = payload.employeeId.strip() if payload.employeeId else None
            if payload.description is not None:
                user.description = payload.description.strip() if payload.description else None

            payload_team_ids = {tr.teamId for tr in payload.teamRoleMapping}

            # Maintainer restriction (keep your existing check)
            if maintainer_team_ids:
                forbidden = payload_team_ids - set(maintainer_team_ids)
                if forbidden:
                    raise HTTPException(
                        status_code=403,
                        detail="Maintainer can only assign users to teams they belong to."
                    )

            # 1) Prefetch existing rows for this user in the payload team scope (single round-trip)
            existing_q = await db.execute(
                select(TeamRoleMap)
                .where(
                    TeamRoleMap.user_id == user.id
                )
            )
            existing_rows = existing_q.scalars().all()

            # Index for quick lookups
            existing_by_pair = {(r.team_id, r.role_id): r for r in existing_rows}
            existing_active_pairs = {(r.team_id, r.role_id) for r in existing_rows if not r.is_deleted}
            existing_all_pairs    = {(r.team_id, r.role_id) for r in existing_rows }  # includes soft-deleted
            
            # 2) Build desired (team, role) pairs from payload (dedupe roles per team)
            desired_pairs = set()
            for team_role_data in payload.teamRoleMapping:
                team_id = int(team_role_data.teamId)
                role_ids = set(int(r) for r in (team_role_data.roleIds or []))  # dedupe
                # You already had the maintainer check here; keeping it to be safe:
                if maintainer_team_ids and team_id not in maintainer_team_ids:
                    raise HTTPException(
                        status_code=403,
                        detail="Maintainer can only assign users to teams they belong to."
                    )
                for role_id in role_ids:
                    desired_pairs.add((int(team_id), int(role_id)))

            # 3) Decide what to add / delete
            # Add if the pair does not exist at all (ignore soft-deleted rows as per your rule)
            
            to_add = desired_pairs - existing_all_pairs
            # Delete if it currently exists and is active but is not in the desired set
            to_delete = existing_active_pairs - desired_pairs
            to_reactivate = desired_pairs & (existing_all_pairs - existing_active_pairs)

            # 4) Insert new pairs (set joined_dt and updated_dt)
            now =  datetime.now(timezone.utc).replace(tzinfo=None)
            for (team_id, role_id) in to_add:
                db.add(TeamRoleMap(
                    user_id=user.id,
                    team_id=team_id,
                    role_id=role_id,
                    is_deleted=False,
                    joined_dt=now,
                    updated_dt=now,
                    updated_by=creator_user.id,
                ))

            # 5) Soft-delete removed pairs (mark is_deleted=True and set updated_dt)
            if to_delete:
                await db.execute(
                    update(TeamRoleMap)
                    .where(
                        TeamRoleMap.user_id == user.id,
                        tuple_(TeamRoleMap.team_id, TeamRoleMap.role_id).in_(list(to_delete)),
                        TeamRoleMap.is_deleted == False,
                    )
                    .values(is_deleted=True, updated_dt=now, updated_by=creator_user.id)
                )
            
            if to_reactivate:
                await db.execute(
                    update(TeamRoleMap)
                    .where(
                        TeamRoleMap.user_id == user.id,
                        tuple_(TeamRoleMap.team_id, TeamRoleMap.role_id).in_(list(to_reactivate)),
                        TeamRoleMap.is_deleted == True,
                    )
                    .values(is_deleted=False, updated_dt=now, updated_by=creator_user.id)
                )

              
            await db.commit()
            print(f"to_add:{to_add},to_delete:{to_delete}")

            return {
                "message": "User updated successfully",
                "data": {
                    "userId": user.id,
                    "firstName": user.first_name,
                    "lastName": user.last_name,
                    "userAlias": user.ldap_id,
                    "email": user.email,
                    "phone": user.phone or "N/A",
                    "employeeId": user.employee_id or "N/A",
                    "description": user.description or "N/A",
                    "status": "active" if user.is_active else "inactive",
                    "teamRoleMapping":payload.teamRoleMapping,
                    "updatedAt": user.updated_dt,
                    "updatedBy": creator_user.ldap_id
                }
            }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.delete("/users", status_code=200)
async def delete_users(payload: DeleteUsersRequest, authorization: str = Header(None)):
    try:
        user_name = await check_authorization(authorization)
        if not user_name:
            raise HTTPException(status_code=401, detail="Unauthorized")

        async with Session() as db:
            # Step 1: Check which user IDs exist
            stmt = select(Users.id).where(Users.id.in_(payload.userIds))
            result = await db.execute(stmt)
            existing_user_ids = [row[0] for row in result.fetchall()]
            
            updater_stmt = select(Users).where(Users.ldap_id == user_name)
            updater = await db.execute(updater_stmt)
            creator_user = updater.scalar_one_or_none()
            
            if existing_user_ids:
                # Step 2: Soft delete by updating is_active = False
                update_stmt = (
                    update(Users)
                    .where(Users.id.in_(existing_user_ids))
                    .values(is_active=False, updated_by = creator_user.id)
                )
                await db.execute(update_stmt)
                await db.commit()

                # Step 3: Verify users are marked as inactive
                verify_stmt = select(Users.id).where(
                    Users.id.in_(existing_user_ids),
                    Users.is_active == True
                )
                verify_result = await db.execute(verify_stmt)
                still_active_ids = [row[0] for row in verify_result.fetchall()]

                if still_active_ids:
                    raise HTTPException(
                        status_code=500,
                        detail="Something went wrong. Unable to mark all users as inactive."
                    )

                return {
                    "status": "SUCCESS",
                    "message": "Marked selected users as inactive successfully."
                }

            return {
                "status": "SUCCESS",
                "message": "No matching user records found to delete."
            }

    except HTTPException:
        raise
    except Exception as e:
        return {
            "status": "FAILURE",
            "message": f"Internal server error: {str(e)}"
        }
