import os
import argparse

def count_markdown_files(directory):
    """
    Count the number of Markdown files (.md and .mdx) in a directory and its subdirectories.
    
    Args:
        directory (str): Path to the directory to search
        
    Returns:
        tuple: (total count of Markdown files, list of file paths)
    """
    markdown_count = 0
    markdown_files = []
    
    # Walk through directory
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.lower().endswith(('.md', '.mdx')):
                markdown_count += 1
                markdown_files.append(os.path.join(root, file))
    
    return markdown_count, markdown_files

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Count Markdown files (.md and .mdx) in a directory and its subdirectories.')
    parser.add_argument('directory', help='Directory path to search for Markdown files')
    parser.add_argument('--list', '-l', action='store_true', help='List all found Markdown files')
    
    args = parser.parse_args()
    
    # Ensure the directory exists
    if not os.path.isdir(args.directory):
        print(f"Error: Directory '{args.directory}' does not exist")
        exit(1)
    
    # Count Markdown files
    count, files = count_markdown_files(args.directory)
    
    # Print results
    print(f"\nFound {count} Markdown files in {args.directory}")
    
    # If --list option is used, print all file paths
    if args.list:
        print("\nMarkdown files found:")
        for file in sorted(files):
            print(f"- {file}") 