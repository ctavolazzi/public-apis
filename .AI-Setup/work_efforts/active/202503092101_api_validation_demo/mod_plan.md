# Code Conductor Modification Plan: Create Folders for Work Efforts

## Current Behavior
Currently, Code Conductor creates a single markdown file for each work effort in the active directory. This makes it difficult to organize supporting files for each work effort.

## Desired Behavior
We want Code Conductor to create a folder for each work effort with a markdown file inside it, so that supporting files can be organized within the same folder structure.

## Modification Steps

1. **Modify Work Effort Manager**
   - In the `create_work_effort` method of `work_efforts/scripts/work_effort_manager.py`:
     - Create a folder with the work effort name/timestamp before creating the markdown file
     - Place the markdown file inside this folder
     - Update references to file paths in the code

2. **Update File Path Handling**
   - Change file path generation to:
     ```python
     folder_name = f"{filename_timestamp}_{safe_title}"
     folder_path = os.path.join(self.active_dir, folder_name)
     file_path = os.path.join(folder_path, "README.md")  # Use README.md as the main file
     ```

3. **Ensure Directory Structure**
   - Add logic to create the work effort directory:
     ```python
     # Create the work effort directory
     if not self._ensure_directory_exists(folder_path):
         logger.error(f"Cannot create work effort directory: {folder_path}")
         return None
     ```

4. **Update References**
   - Update in-memory cache with the new directory structure
   - Update event emission to include directory information

## Testing Plan
1. Test creating new work efforts and verify that folders are created
2. Test accessing existing work efforts to ensure backward compatibility
3. Test moving files in and out of work effort folders
4. Test work effort lifecycle (creation, update, completion, archiving)

## Additional Considerations
- Consider adding a command to convert existing work efforts to the new folder structure
- Ensure that work effort listing and searching features still work with the new structure
- Update documentation to reflect the new folder-based approach