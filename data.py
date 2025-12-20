import scipy

# load data from a .mat file
def load_mat_file(file_path):
    data = scipy.io.loadmat(file_path)
        
    return data['DATA'] 